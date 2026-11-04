"""
GoldenWord — Centralized, Thread-Safe, Atomic JSON Storage Service
==================================================================
Ce module assure la persistance absolue, atomique et thread-safe de toutes les
données de la plateforme GoldenWord sous forme de fichiers JSON, en parfaite
synchronisation avec la base SQLite et compatible avec les déploiements Render.

Tables logiques gérées :
- institutions.json : Écoles, établissements, utilisateurs, rôles, hash mot de passe
- quotes.json       : Citations pédagogiques, langues, catégories, auteurs, niveaux
- rooms.json        : Salles et sessions de jeu, mots cibles, lettres mélangées
- players.json      : Joueurs et participants inscrits
- answers.json      : Réponses, prix calculés/suggérés, scores finaux, décisions jury, gagnants
- games.json        : Historique des parties
- settings.json     : Paramètres généraux, codes PIN, période d'essai 7 jours, abonnements
"""

import os
import sys
import json
import shutil
import threading
from datetime import datetime, timedelta
from pathlib import Path

try:
    from datetime import UTC
except ImportError:
    from datetime import timezone
    UTC = timezone.utc

from .config import Config

# Verrous de synchronisation par collection pour garantir le thread-safety
_LOCKS = {
    'institutions': threading.RLock(),
    'quotes': threading.RLock(),
    'rooms': threading.RLock(),
    'players': threading.RLock(),
    'answers': threading.RLock(),
    'games': threading.RLock(),
    'settings': threading.RLock(),
}

def get_storage_dir() -> Path:
    """Détermine le chemin absolu et stable du dossier de stockage JSON"""
    if os.getenv("DATA_DIR"):
        target = Path(os.getenv("DATA_DIR")) / "json_data"
    elif getattr(sys, 'frozen', False):
        target = Path(sys.executable).parent / "instance" / "json_data"
    else:
        target = Config.BASE_DIR / "instance" / "json_data"

    target.mkdir(parents=True, exist_ok=True)
    return target

STORAGE_DIR = get_storage_dir()


def _get_lock(collection: str) -> threading.RLock:
    if collection not in _LOCKS:
        _LOCKS[collection] = threading.RLock()
    return _LOCKS[collection]


def _get_file_path(collection: str) -> Path:
    return STORAGE_DIR / f"{collection}.json"


def _get_bak_path(collection: str) -> Path:
    return STORAGE_DIR / f"{collection}.bak"


def atomic_write_json(collection: str, data) -> bool:
    """
    Écrit les données de manière atomique et thread-safe :
    1. Sérialisation JSON vérifiée
    2. Écriture dans un fichier temporaire .tmp avec fsync
    3. Copie de sauvegarde .bak du fichier existant
    4. Remplacement atomique via os.replace
    """
    lock = _get_lock(collection)
    with lock:
        target_path = _get_file_path(collection)
        tmp_path = STORAGE_DIR / f"{collection}.tmp"
        bak_path = _get_bak_path(collection)

        try:
            # 1. Écriture dans le fichier temporaire
            with open(tmp_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2, default=str)
                f.flush()
                os.fsync(f.fileno())

            # 2. Sauvegarde du fichier précédent si valide
            if target_path.exists() and target_path.stat().st_size > 0:
                try:
                    shutil.copy2(target_path, bak_path)
                except Exception as bak_err:
                    print(f"⚠️ [JSON Backup Warning] Impossible de créer .bak pour {collection}: {bak_err}")

            # 3. Remplacement atomique
            os.replace(tmp_path, target_path)
            return True

        except Exception as e:
            print(f"❌ [JSON Write Error] Échec de l'écriture atomique pour '{collection}': {e}")
            if tmp_path.exists():
                try:
                    tmp_path.unlink()
                except Exception:
                    pass
            return False


def read_json_safe(collection: str, default_val=None):
    """
    Lit un fichier JSON de manière sécurisée avec récupération automatique :
    - Si le fichier principal est corrompu, tente de lire la sauvegarde .bak
    - Préserve les fichiers corrompus pour inspection au lieu de les écraser
    """
    if default_val is None:
        default_val = [] if collection != 'settings' else {}

    lock = _get_lock(collection)
    with lock:
        target_path = _get_file_path(collection)
        bak_path = _get_bak_path(collection)

        # 1. Tenter la lecture du fichier principal
        if target_path.exists() and target_path.stat().st_size > 0:
            try:
                with open(target_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as read_err:
                print(f"⚠️ [JSON Read Error] Fichier '{collection}.json' corrompu: {read_err}")
                # Archiver le fichier corrompu
                try:
                    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                    corrupt_archive = STORAGE_DIR / f"{collection}.corrupt.{ts}.json"
                    shutil.copy2(target_path, corrupt_archive)
                    print(f"📦 [Archive Corrompue] Sauvegardée dans: {corrupt_archive}")
                except Exception:
                    pass

        # 2. Tenter la lecture de la sauvegarde .bak
        if bak_path.exists() and bak_path.stat().st_size > 0:
            try:
                with open(bak_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    print(f"🔄 [JSON Recovery] Récupération réussie depuis {collection}.bak")
                    # Restaurer le fichier principal
                    shutil.copy2(bak_path, target_path)
                    return data
            except Exception as bak_err:
                print(f"❌ [JSON Bak Error] La sauvegarde {collection}.bak est aussi illisible: {bak_err}")

        # 3. Retourner la valeur par défaut si aucun fichier n'existe
        return default_val


# ==============================================================================
# GESTION DES PARAMÈTRES ET ABONNEMENTS / PÉRIODE D'ESSAI (7 JOURS)
# ==============================================================================

def load_settings() -> dict:
    """Charge les paramètres généraux avec initialisation de la période d'essai 7 jours"""
    settings = read_json_safe('settings', default_val={})
    modified = False

    now_iso = datetime.now(UTC).isoformat()
    if 'created_at' not in settings:
        settings['created_at'] = now_iso
        modified = True

    if 'platform_name' not in settings:
        settings['platform_name'] = "GoldenWord — الكلمة الذهبية"
        modified = True

    if 'admin_pin' not in settings:
        settings['admin_pin'] = Config.ADMIN_PIN
        modified = True

    if 'host_pin' not in settings:
        settings['host_pin'] = getattr(Config, 'HOST_PIN', '2026')
        modified = True

    if 'default_language' not in settings:
        settings['default_language'] = 'ar'
        modified = True

    # Période d'essai de sept (7) jours
    if 'trial_started_at' not in settings:
        settings['trial_started_at'] = now_iso
        settings['trial_duration_days'] = 7
        settings['subscription_status'] = 'trial'  # trial | active | expired
        modified = True

    if modified:
        atomic_write_json('settings', settings)

    return settings


def save_settings(new_settings: dict) -> bool:
    """Met à jour et persiste les paramètres généraux de façon thread-safe"""
    with _get_lock('settings'):
        current = load_settings()
        current.update(new_settings)
        current['updated_at'] = datetime.now(UTC).isoformat()
        return atomic_write_json('settings', current)


def get_trial_info() -> dict:
    """Calcule le statut exact de la période d'essai de 7 jours"""
    settings = load_settings()
    started_str = settings.get('trial_started_at')
    try:
        started_dt = datetime.fromisoformat(started_str)
    except Exception:
        started_dt = datetime.now(UTC)

    duration = settings.get('trial_duration_days', 7)
    expires_dt = started_dt + timedelta(days=duration)
    now_dt = datetime.now(UTC)

    remaining_delta = expires_dt - now_dt
    days_left = max(0, remaining_delta.days)
    hours_left = max(0, int(remaining_delta.seconds / 3600))
    is_active = now_dt < expires_dt

    return {
        'subscription_status': 'active' if settings.get('subscription_status') == 'active' else ('trial' if is_active else 'expired'),
        'is_trial_active': is_active,
        'trial_started_at': started_dt.isoformat(),
        'trial_expires_at': expires_dt.isoformat(),
        'days_remaining': days_left,
        'hours_remaining': hours_left,
        'duration_days': duration
    }


# ==============================================================================
# OPÉRATIONS CRUD SPÉCIFIQUES POUR CHAQUE COLLECTION JSON
# ==============================================================================

# --- 1. Institutions ---
def load_institutions() -> list:
    return read_json_safe('institutions', default_val=[])

def save_institutions(items: list) -> bool:
    return atomic_write_json('institutions', items)

def upsert_institution(inst_dict: dict) -> bool:
    with _get_lock('institutions'):
        items = load_institutions()
        inst_id = inst_dict.get('id')
        name = inst_dict.get('name')

        updated = False
        for i, it in enumerate(items):
            if (inst_id and it.get('id') == inst_id) or (name and it.get('name', '').lower() == name.lower()):
                items[i].update(inst_dict)
                updated = True
                break

        if not updated:
            if not inst_id:
                max_id = max([it.get('id', 0) for it in items], default=0)
                inst_dict['id'] = max_id + 1
            items.append(inst_dict)

        return save_institutions(items)

def delete_institution(inst_id: int) -> bool:
    with _get_lock('institutions'):
        items = load_institutions()
        filtered = [it for it in items if it.get('id') != inst_id]
        return save_institutions(filtered)


# --- 2. Quotes ---
def load_quotes() -> list:
    return read_json_safe('quotes', default_val=[])

def save_quotes(items: list) -> bool:
    return atomic_write_json('quotes', items)

def upsert_quote(quote_dict: dict) -> bool:
    with _get_lock('quotes'):
        items = load_quotes()
        q_id = quote_dict.get('id')
        text = quote_dict.get('text') or quote_dict.get('quote')

        updated = False
        for i, it in enumerate(items):
            if (q_id and it.get('id') == q_id) or (text and (it.get('text') == text or it.get('quote') == text)):
                items[i].update(quote_dict)
                updated = True
                break

        if not updated:
            if not q_id:
                max_id = max([it.get('id', 0) for it in items], default=0)
                quote_dict['id'] = max_id + 1
            items.append(quote_dict)

        return save_quotes(items)

def delete_quote(quote_id: int) -> bool:
    with _get_lock('quotes'):
        items = load_quotes()
        filtered = [it for it in items if it.get('id') != quote_id]
        return save_quotes(filtered)


# --- 3. Rooms ---
def load_rooms() -> list:
    return read_json_safe('rooms', default_val=[])

def save_rooms(items: list) -> bool:
    return atomic_write_json('rooms', items)

def upsert_room(room_dict: dict) -> bool:
    with _get_lock('rooms'):
        items = load_rooms()
        room_code = str(room_dict.get('room_code', '')).upper()
        r_id = room_dict.get('id')

        updated = False
        for i, it in enumerate(items):
            if (room_code and str(it.get('room_code', '')).upper() == room_code) or (r_id and it.get('id') == r_id):
                items[i].update(room_dict)
                updated = True
                break

        if not updated:
            if not r_id:
                max_id = max([it.get('id', 0) for it in items], default=0)
                room_dict['id'] = max_id + 1
            items.append(room_dict)

        return save_rooms(items)

def delete_room(room_code: str) -> bool:
    with _get_lock('rooms'):
        items = load_rooms()
        code_up = str(room_code).strip().upper()
        filtered = [it for it in items if str(it.get('room_code', '')).strip().upper() != code_up and str(it.get('id')) != code_up]
        return save_rooms(filtered)


# --- 4. Players ---
def load_players() -> list:
    return read_json_safe('players', default_val=[])

def save_players(items: list) -> bool:
    return atomic_write_json('players', items)

def upsert_player(player_dict: dict) -> bool:
    with _get_lock('players'):
        items = load_players()
        p_id = player_dict.get('id')
        name = player_dict.get('name')
        game_id = player_dict.get('game_id')

        updated = False
        for i, it in enumerate(items):
            if (p_id and it.get('id') == p_id) or (name and it.get('name') == name and it.get('game_id') == game_id):
                items[i].update(player_dict)
                updated = True
                break

        if not updated:
            if not p_id:
                max_id = max([it.get('id', 0) for it in items], default=0)
                player_dict['id'] = max_id + 1
            items.append(player_dict)

        return save_players(items)

def delete_player(player_id: int) -> bool:
    with _get_lock('players'):
        items = load_players()
        filtered = [it for it in items if it.get('id') != player_id]
        return save_players(filtered)


# --- 5. Answers ---
def load_answers() -> list:
    return read_json_safe('answers', default_val=[])

def save_answers(items: list) -> bool:
    return atomic_write_json('answers', items)

def upsert_answer(answer_dict: dict) -> bool:
    with _get_lock('answers'):
        items = load_answers()
        ans_id = answer_dict.get('id')
        player_id = answer_dict.get('player_id')
        room_code = answer_dict.get('room_code')
        submitted_word = answer_dict.get('submitted_word')

        updated = False
        for i, it in enumerate(items):
            if (ans_id and it.get('id') == ans_id) or (
                player_id and it.get('player_id') == player_id and
                room_code and it.get('room_code') == room_code and
                submitted_word and it.get('submitted_word') == submitted_word
            ):
                items[i].update(answer_dict)
                updated = True
                break

        if not updated:
            if not ans_id:
                max_id = max([it.get('id', 0) for it in items], default=0)
                answer_dict['id'] = max_id + 1
            items.append(answer_dict)

        return save_answers(items)

def delete_answer(answer_id: int) -> bool:
    with _get_lock('answers'):
        items = load_answers()
        filtered = [it for it in items if it.get('id') != answer_id]
        return save_answers(filtered)


# --- 6. Games ---
def load_games() -> list:
    return read_json_safe('games', default_val=[])

def save_games(items: list) -> bool:
    return atomic_write_json('games', items)

def upsert_game(game_dict: dict) -> bool:
    with _get_lock('games'):
        items = load_games()
        g_id = game_dict.get('id')

        updated = False
        for i, it in enumerate(items):
            if g_id and it.get('id') == g_id:
                items[i].update(game_dict)
                updated = True
                break

        if not updated:
            if not g_id:
                max_id = max([it.get('id', 0) for it in items], default=0)
                game_dict['id'] = max_id + 1
            items.append(game_dict)

        return save_games(items)


# ==============================================================================
# SYNCHRONISATION BIDIRECTIONNELLE AVEC SQLITE (Modèles SQLAlchemy)
# ==============================================================================

def sync_db_to_json(db_session, models) -> dict:
    """Exporte l'intégralité des tables SQLite vers les fichiers JSON correspondants en fusionnant pour éviter toute perte"""
    Institution = models.get('Institution')
    Quote = models.get('Quote')
    Room = models.get('Room')
    Player = models.get('Player')
    Answer = models.get('Answer')
    Game = models.get('Game')

    stats = {}

    def merge_records(db_items, existing_json_items, key='id', alt_key=None):
        merged = list(db_items)
        db_ids = {it[key] for it in db_items if key in it and it[key] is not None}
        db_alt = {it[alt_key] for it in db_items if alt_key and alt_key in it and it[alt_key]} if alt_key else set()

        for item in existing_json_items:
            i_id = item.get(key)
            i_alt = item.get(alt_key) if alt_key else None
            if (i_id is not None and i_id in db_ids) or (i_alt is not None and i_alt in db_alt):
                continue
            merged.append(item)
        return merged

    try:
        if Institution:
            insts = [i.to_dict() for i in Institution.query.all()]
            merged_insts = merge_records(insts, load_institutions(), key='id', alt_key='name')
            save_institutions(merged_insts)
            stats['institutions'] = len(merged_insts)

        if Quote:
            quotes = [q.to_dict() for q in Quote.query.all()]
            merged_quotes = merge_records(quotes, load_quotes(), key='id', alt_key='text')
            save_quotes(merged_quotes)
            stats['quotes'] = len(merged_quotes)

        if Room:
            rooms = [r.to_dict() for r in Room.query.all()]
            merged_rooms = merge_records(rooms, load_rooms(), key='room_code', alt_key='id')
            save_rooms(merged_rooms)
            stats['rooms'] = len(merged_rooms)

        if Player:
            players = [p.to_dict() for p in Player.query.all()]
            merged_players = merge_records(players, load_players(), key='id')
            save_players(merged_players)
            stats['players'] = len(merged_players)

        if Answer:
            answers = [a.to_dict() for a in Answer.query.all()]
            merged_answers = merge_records(answers, load_answers(), key='id')
            save_answers(merged_answers)
            stats['answers'] = len(merged_answers)

        if Game:
            games = [g.to_dict() for g in Game.query.all()]
            merged_games = merge_records(games, load_games(), key='id')
            save_games(merged_games)
            stats['games'] = len(merged_games)

        load_settings()  # S'assure que settings.json existe
        stats['settings'] = 1
        print(f"✅ [Sync DB->JSON] Synchronisation terminée avec succès: {stats}")

    except Exception as e:
        print(f"⚠️ [Sync DB->JSON Warning] Erreur partielle lors de la synchronisation: {e}")

    return stats


def sync_json_to_db(db_session, models) -> dict:
    """Restaure les données depuis les fichiers JSON vers la base SQLite en préservant fidèlement les identifiants originaux"""
    Institution = models.get('Institution')
    Quote = models.get('Quote')
    Room = models.get('Room')
    Player = models.get('Player')
    Answer = models.get('Answer')
    Game = models.get('Game')

    restored = {}

    try:
        # 1. Institutions
        if Institution:
            json_insts = load_institutions()
            existing_ids = {r[0] for r in db_session.query(Institution.id).all()}
            existing_names = {r[0].lower() for r in db_session.query(Institution.name).all() if r[0]}
            c = 0
            for it in json_insts:
                i_id = it.get('id')
                name = it.get('name', '')
                if (i_id and i_id in existing_ids) or (name and name.lower() in existing_names):
                    continue
                kwargs = {
                    'name': name,
                    'type': it.get('type', 'educational'),
                    'username': it.get('username', f"user_{c}_{i_id or 0}"),
                    'email': it.get('email', ''),
                    'role': it.get('role', 'teacher')
                }
                if i_id:
                    kwargs['id'] = i_id
                new_inst = Institution(**kwargs)
                new_inst.password_hash = it.get('password_hash', '')
                if not new_inst.password_hash:
                    new_inst.set_password('1234')
                db_session.add(new_inst)
                if i_id:
                    existing_ids.add(i_id)
                if name:
                    existing_names.add(name.lower())
                c += 1
            if c > 0:
                db_session.commit()
            restored['institutions'] = c

        # 2. Quotes
        if Quote:
            json_quotes = load_quotes()
            existing_ids = {r[0] for r in db_session.query(Quote.id).all()}
            existing_texts = {r[0] for r in db_session.query(Quote.text).all() if r[0]}
            c = 0
            for it in json_quotes:
                text_val = it.get('text') or it.get('quote')
                q_id = it.get('id')
                if not text_val or (q_id and q_id in existing_ids) or (text_val in existing_texts):
                    continue
                kwargs = {
                    'text': text_val,
                    'language': it.get('language', 'ar'),
                    'category': it.get('category', 'عام'),
                    'author': it.get('author', 'حكمة'),
                    'age_group': it.get('age_group', 'kids'),
                    'educational_level': it.get('educational_level', 'التعليم المتوسط والابتدائي'),
                    'is_active': it.get('is_active', True),
                    'likes_count': it.get('likes_count', 0),
                    'views_count': it.get('views_count', 0)
                }
                if q_id:
                    kwargs['id'] = q_id
                    existing_ids.add(q_id)
                existing_texts.add(text_val)
                q = Quote(**kwargs)
                db_session.add(q)
                c += 1
            if c > 0:
                db_session.commit()
            restored['quotes'] = c

        # 3. Rooms
        if Room:
            json_rooms = load_rooms()
            existing_ids = {r[0] for r in db_session.query(Room.id).all()}
            existing_codes = {r[0].upper() for r in db_session.query(Room.room_code).all() if r[0]}
            c = 0
            for it in json_rooms:
                code = str(it.get('room_code', '')).upper()
                r_id = it.get('id')
                if not code or (r_id and r_id in existing_ids) or (code in existing_codes):
                    continue
                kwargs = {
                    'room_code': code,
                    'room_name': it.get('room_name', f'غرفة {code}'),
                    'activity': it.get('activity') or it.get('room_name', f'غرفة {code}'),
                    'quote': it.get('quote', ''),
                    'target_word': it.get('target_word', ''),
                    'scrambled_letters': it.get('scrambled_letters', ''),
                    'letter_order': it.get('letter_order', {}),
                    'language': it.get('language', 'ar'),
                    'institution': it.get('institution', '')
                }
                if r_id:
                    kwargs['id'] = r_id
                    existing_ids.add(r_id)
                existing_codes.add(code)
                r = Room(**kwargs)
                db_session.add(r)
                c += 1
            if c > 0:
                db_session.commit()
            restored['rooms'] = c

        # 4. Games
        if Game:
            json_games = load_games()
            existing_ids = {r[0] for r in db_session.query(Game.id).all()}
            c = 0
            for it in json_games:
                g_id = it.get('id')
                if g_id and g_id in existing_ids:
                    continue
                kwargs = {
                    'language': it.get('language', 'ar'),
                    'quote': it.get('quote', ''),
                    'target_word': it.get('target_word', ''),
                    'scrambled_letters': it.get('scrambled_letters', '')
                }
                if g_id:
                    kwargs['id'] = g_id
                    existing_ids.add(g_id)
                g = Game(**kwargs)
                db_session.add(g)
                c += 1
            if c > 0:
                db_session.commit()
            restored['games'] = c

        # 5. Players
        if Player:
            json_players = load_players()
            existing_ids = {r[0] for r in db_session.query(Player.id).all()}
            all_game_ids = {r[0] for r in db_session.query(Game.id).all()} if Game else set()
            c = 0
            for it in json_players:
                p_id = it.get('id')
                name = it.get('name')
                if not name or (p_id and p_id in existing_ids):
                    continue
                gid = it.get('game_id')
                if gid and gid not in all_game_ids:
                    gid = None
                kwargs = {
                    'name': name,
                    'email': it.get('email', ''),
                    'game_id': gid
                }
                if p_id:
                    kwargs['id'] = p_id
                    existing_ids.add(p_id)
                p = Player(**kwargs)
                db_session.add(p)
                c += 1
            if c > 0:
                db_session.commit()
            restored['players'] = c

        # 6. Answers
        if Answer:
            json_answers = load_answers()
            existing_ids = {r[0] for r in db_session.query(Answer.id).all()}
            all_player_ids = {r[0] for r in db_session.query(Player.id).all()} if Player else set()
            all_game_ids = {r[0] for r in db_session.query(Game.id).all()} if Game else set()
            c = 0
            for it in json_answers:
                a_id = it.get('id')
                if a_id and a_id in existing_ids:
                    continue
                pid = it.get('player_id')
                if pid and pid not in all_player_ids:
                    pid = None
                gid = it.get('game_id')
                if gid and gid not in all_game_ids:
                    gid = None
                kwargs = {
                    'player_id': pid,
                    'game_id': gid,
                    'room_code': it.get('room_code'),
                    'submitted_word': it.get('submitted_word', ''),
                    'suggested_price': it.get('suggested_price', 0),
                    'calculated_price': it.get('calculated_price', 0),
                    'final_score': it.get('final_score', 0),
                    'is_valid': it.get('is_valid', False),
                    'uses_valid_letters': it.get('uses_valid_letters', False),
                    'is_word_accepted': it.get('is_word_accepted'),
                    'is_price_correct': it.get('is_price_correct'),
                    'player_rank': it.get('player_rank'),
                    'is_winner': it.get('is_winner', False),
                    'language': it.get('language', 'ar'),
                    'scrambled_letters': it.get('scrambled_letters', '')
                }
                if a_id:
                    kwargs['id'] = a_id
                    existing_ids.add(a_id)
                a = Answer(**kwargs)
                db_session.add(a)
                c += 1
            if c > 0:
                db_session.commit()
            restored['answers'] = c

        # Pour PostgreSQL (Supabase), réaligner les séquences SERIAL après l'insertion des identifiants existants
        try:
            bind = db_session.get_bind()
            if bind and bind.dialect.name == 'postgresql':
                from sqlalchemy import text
                for tbl in ['institution', 'quote', 'room', 'game', 'player', 'answer']:
                    try:
                        db_session.execute(text(f"SELECT setval(pg_get_serial_sequence('{tbl}', 'id'), COALESCE((SELECT MAX(id) FROM {tbl}), 1), true);"))
                        db_session.commit()
                    except Exception:
                        db_session.rollback()
                print("🐘 [Supabase / PostgreSQL] تم ضبط سلاسل المفاتيح الأساسية (Sequences) بنجاح.")
        except Exception as seq_err:
            pass

        print(f"📥 [Sync JSON->DB] Données restaurées dans la base de données: {restored}")

    except Exception as e:
        db_session.rollback()
        print(f"⚠️ [Sync JSON->DB Error] {e}")

    return restored


# ==============================================================================
# RAPPORT DE STATUT DU STOCKAGE ET DIAGNOSTIC RENDER
# ==============================================================================

def get_storage_diagnostic() -> dict:
    """Fournit un audit complet de l'état de persistance des fichiers JSON et de Render"""
    is_render = bool(os.environ.get('RENDER'))
    data_dir_env = os.environ.get('DATA_DIR')

    # Vérification si le dossier est sur un montage persistant
    has_persistent_disk = False
    if is_render:
        if data_dir_env and (data_dir_env.startswith('/var') or data_dir_env.startswith('/data') or os.path.exists(data_dir_env)):
            has_persistent_disk = True
    else:
        # En local, le disque est toujours persistant
        has_persistent_disk = True

    files_info = {}
    collections = ['institutions', 'quotes', 'rooms', 'players', 'answers', 'games', 'settings']
    total_size = 0

    for col in collections:
        fp = _get_file_path(col)
        bak = _get_bak_path(col)
        info = {
            'exists': fp.exists(),
            'size_bytes': fp.stat().st_size if fp.exists() else 0,
            'last_modified': datetime.fromtimestamp(fp.stat().st_mtime).isoformat() if fp.exists() else None,
            'backup_exists': bak.exists(),
            'items_count': 0
        }
        if fp.exists():
            total_size += info['size_bytes']
            try:
                data = read_json_safe(col)
                info['items_count'] = len(data) if isinstance(data, (list, dict)) else 0
            except Exception:
                pass
        files_info[col] = info

    db_uri = getattr(Config, 'SQLALCHEMY_DATABASE_URI', '')
    is_postgres = 'postgres' in str(db_uri).lower()
    db_type = 'Supabase PostgreSQL' if is_postgres else 'SQLite Local'

    return {
        'status': 'healthy',
        'is_render': is_render,
        'has_persistent_disk': has_persistent_disk,
        'database_type': db_type,
        'is_supabase_connected': is_postgres,
        'storage_type': 'Supabase PostgreSQL' if is_postgres else ('Render Persistent Disk' if (is_render and has_persistent_disk) else ('Local Disk (Persistent)' if not is_render else 'Render Ephemeral (Needs Disk Configuration)')),
        'data_dir_env': data_dir_env,
        'storage_path': str(STORAGE_DIR.resolve()),
        'sqlite_db_path': str(Config.DB_PATH.resolve()),
        'total_storage_size_bytes': total_size,
        'trial_info': get_trial_info(),
        'files': files_info
    }


def export_full_backup() -> dict:
    """Génère un dictionnaire complet de sauvegarde de toutes les données du projet"""
    return {
        'version': '2.0.0',
        'exported_at': datetime.now(UTC).isoformat(),
        'institutions': load_institutions(),
        'quotes': load_quotes(),
        'rooms': load_rooms(),
        'players': load_players(),
        'answers': load_answers(),
        'games': load_games(),
        'settings': load_settings()
    }


def import_full_backup(backup_data: dict, db_session=None, models=None) -> dict:
    """Restaure l'intégralité d'une sauvegarde dans les fichiers JSON et dans SQLite"""
    counts = {}
    if not isinstance(backup_data, dict):
        raise ValueError("Format de sauvegarde JSON invalide (un dictionnaire est attendu)")

    if 'institutions' in backup_data and isinstance(backup_data['institutions'], list):
        save_institutions(backup_data['institutions'])
        counts['institutions'] = len(backup_data['institutions'])

    if 'quotes' in backup_data and isinstance(backup_data['quotes'], list):
        save_quotes(backup_data['quotes'])
        counts['quotes'] = len(backup_data['quotes'])

    if 'rooms' in backup_data and isinstance(backup_data['rooms'], list):
        save_rooms(backup_data['rooms'])
        counts['rooms'] = len(backup_data['rooms'])

    if 'players' in backup_data and isinstance(backup_data['players'], list):
        save_players(backup_data['players'])
        counts['players'] = len(backup_data['players'])

    if 'answers' in backup_data and isinstance(backup_data['answers'], list):
        save_answers(backup_data['answers'])
        counts['answers'] = len(backup_data['answers'])

    if 'games' in backup_data and isinstance(backup_data['games'], list):
        save_games(backup_data['games'])
        counts['games'] = len(backup_data['games'])

    if 'settings' in backup_data and isinstance(backup_data['settings'], dict):
        save_settings(backup_data['settings'])
        counts['settings'] = 1

    if db_session and models:
        sync_json_to_db(db_session, models)

    return counts
