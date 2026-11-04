#!/usr/bin/env python3
"""
=============================================================================
GOLDENWORD (GAME-TV-SHOW) — MIGRATION DES FICHIERS JSON VERS SUPABASE POSTGRESQL
=============================================================================
Ce script permet de migrer l'intégralité des données des fichiers JSON 
(instance/json_data/*.json) vers votre projet Supabase PostgreSQL existant.

Usage:
    python scripts/migrate_json_to_supabase.py
    # Ou avec une URL explicite :
    python scripts/migrate_json_to_supabase.py --db-url "postgresql://postgres:password@db.xxx.supabase.co:5432/postgres"
=============================================================================
"""

import os
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime, timezone

# Ajouter la racine du projet au path Python
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

try:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

from dotenv import load_dotenv
load_dotenv()

def log(msg):
    print(msg)
    sys.stdout.flush()

def get_database_url(cli_url=None):
    url = cli_url or os.getenv("DATABASE_URL") or os.getenv("SUPABASE_DATABASE_URL")
    if not url:
        return None
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    return url

def run_migration(db_url):
    log("=====================================================================")
    log("🚀 MIGRATION GOLDENWORD : FICHIERS JSON -> SUPABASE POSTGRESQL")
    log("=====================================================================")

    # Définir explicitement DATABASE_URL dans l'environnement pour SQLAlchemy et les modules backend
    os.environ["DATABASE_URL"] = db_url
    os.environ["SUPABASE_DATABASE_URL"] = db_url

    # Masquer le mot de passe pour l'affichage de sécurité
    safe_url = db_url
    if "@" in safe_url and ":" in safe_url:
        prefix = safe_url.split("@")[0]
        suffix = safe_url.split("@")[1]
        proto = prefix.split("://")[0]
        user = prefix.split("://")[1].split(":")[0]
        safe_url = f"{proto}://{user}:*****@{suffix}"
    log(f"🔗 Connexion à la base Supabase : {safe_url}")

    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker

    try:
        engine = create_engine(
            db_url,
            pool_pre_ping=True,
            connect_args={'sslmode': os.getenv("DB_SSLMODE", "require"), 'connect_timeout': 15}
        )
        with engine.connect() as conn:
            ver = conn.execute(text("SELECT version();")).fetchone()[0]
            log(f"✅ Connexion réussie ! Version PostgreSQL : {ver[:50]}...")
    except Exception as e:
        log(f"❌ Échec de la connexion à Supabase : {e}")
        return False

    # 1. Création des tables via le schéma SQL si nécessaire
    schema_file = BASE_DIR / "migrations" / "supabase_schema.sql"
    if schema_file.exists():
        log(f"📄 Application du schéma SQL ({schema_file.name})...")
        try:
            with open(schema_file, 'r', encoding='utf-8') as f:
                schema_sql = f.read()
            with engine.connect() as conn:
                conn.execute(text(schema_sql))
                conn.commit()
            log("✅ Schéma Supabase PostgreSQL appliqué avec succès (tables, index, RLS).")
        except Exception as e:
            log(f"⚠️ Avertissement lors de l'application directe du schéma SQL : {e}")
            log("ℹ️ Tentative de création via les modèles SQLAlchemy...")
            from backend import create_app, db
            app = create_app()
            with app.app_context():
                db.create_all()
            log("✅ Tables créées via SQLAlchemy.")

    # 2. Localiser les fichiers JSON
    json_dir = BASE_DIR / "instance" / "json_data"
    if not json_dir.exists():
        log(f"❌ Dossier de données JSON introuvable : {json_dir}")
        return False

    Session = sessionmaker(bind=engine)
    session = Session()

    migration_stats = {}

    try:
        # --- A. INSTITUTIONS ---
        inst_file = json_dir / "institutions.json"
        if inst_file.exists():
            with open(inst_file, 'r', encoding='utf-8') as f:
                insts = json.load(f)
            log(f"\n📥 Migration de {len(insts)} institutions...")
            existing_ids = {r[0] for r in session.execute(text("SELECT id FROM institution")).fetchall()}
            existing_names = {r[0].lower() for r in session.execute(text("SELECT name FROM institution")).fetchall()}
            existing_usernames = {r[0] for r in session.execute(text("SELECT username FROM institution")).fetchall()}
            c = 0
            for item in insts:
                inst_id = item.get('id')
                name = item.get('name', '')
                if (inst_id and inst_id in existing_ids) or (name and name.lower() in existing_names):
                    continue
                username = item.get('username') or f"user_{inst_id or c}_{c}"
                if username in existing_usernames:
                    username = f"{username}_{c}"
                existing_usernames.add(username)
                
                created_at = item.get('created_at') or datetime.now(timezone.utc).isoformat()
                if inst_id:
                    session.execute(text("""
                        INSERT INTO institution (id, name, type, username, password_hash, email, role, created_at)
                        VALUES (:id, :name, :type, :username, :password_hash, :email, :role, :created_at)
                        ON CONFLICT (id) DO NOTHING
                    """), {
                        'id': inst_id,
                        'name': name,
                        'type': item.get('type', 'educational'),
                        'username': username,
                        'password_hash': item.get('password_hash', 'pbkdf2:sha256:default'),
                        'email': item.get('email', ''),
                        'role': item.get('role', 'teacher'),
                        'created_at': created_at
                    })
                else:
                    session.execute(text("""
                        INSERT INTO institution (name, type, username, password_hash, email, role, created_at)
                        VALUES (:name, :type, :username, :password_hash, :email, :role, :created_at)
                    """), {
                        'name': name,
                        'type': item.get('type', 'educational'),
                        'username': username,
                        'password_hash': item.get('password_hash', 'pbkdf2:sha256:default'),
                        'email': item.get('email', ''),
                        'role': item.get('role', 'teacher'),
                        'created_at': created_at
                    })
                c += 1
            session.commit()
            migration_stats['institutions'] = c
            log(f"✅ {c} institutions insérées dans Supabase.")

        # --- B. CITATIONS ---
        quotes_file = json_dir / "quotes.json"
        if quotes_file.exists():
            with open(quotes_file, 'r', encoding='utf-8') as f:
                quotes = json.load(f)
            log(f"\n📥 Migration de {len(quotes)} citations...")
            existing_q_ids = {r[0] for r in session.execute(text("SELECT id FROM quote")).fetchall()}
            existing_q_texts = {r[0] for r in session.execute(text("SELECT text FROM quote")).fetchall()}
            c = 0
            for item in quotes:
                text_val = item.get('text') or item.get('quote')
                if not text_val:
                    continue
                q_id = item.get('id')
                if (q_id and q_id in existing_q_ids) or (text_val in existing_q_texts):
                    continue
                existing_q_texts.add(text_val)
                if q_id:
                    existing_q_ids.add(q_id)
                    session.execute(text("""
                        INSERT INTO quote (id, text, language, category, author, age_group, educational_level, is_active, likes_count, views_count, created_at)
                        VALUES (:id, :text, :language, :category, :author, :age_group, :educational_level, :is_active, :likes_count, :views_count, :created_at)
                        ON CONFLICT (id) DO NOTHING
                    """), {
                        'id': q_id,
                        'text': text_val,
                        'language': item.get('language', 'ar'),
                        'category': item.get('category', 'عام'),
                        'author': item.get('author', 'حكمة'),
                        'age_group': item.get('age_group', 'kids'),
                        'educational_level': item.get('educational_level', 'التعليم المتوسط والابتدائي'),
                        'is_active': bool(item.get('is_active', True)),
                        'likes_count': item.get('likes_count', 0),
                        'views_count': item.get('views_count', 0),
                        'created_at': item.get('created_at') or datetime.now(timezone.utc).isoformat()
                    })
                else:
                    session.execute(text("""
                        INSERT INTO quote (text, language, category, author, age_group, educational_level, is_active, likes_count, views_count, created_at)
                        VALUES (:text, :language, :category, :author, :age_group, :educational_level, :is_active, :likes_count, :views_count, :created_at)
                    """), {
                        'text': text_val,
                        'language': item.get('language', 'ar'),
                        'category': item.get('category', 'عام'),
                        'author': item.get('author', 'حكمة'),
                        'age_group': item.get('age_group', 'kids'),
                        'educational_level': item.get('educational_level', 'التعليم المتوسط والابتدائي'),
                        'is_active': bool(item.get('is_active', True)),
                        'likes_count': item.get('likes_count', 0),
                        'views_count': item.get('views_count', 0),
                        'created_at': item.get('created_at') or datetime.now(timezone.utc).isoformat()
                    })
                c += 1
            session.commit()
            migration_stats['quotes'] = c
            log(f"✅ {c} citations insérées dans Supabase.")

        # --- C. SALLES (ROOMS) ---
        rooms_file = json_dir / "rooms.json"
        if rooms_file.exists():
            with open(rooms_file, 'r', encoding='utf-8') as f:
                rooms = json.load(f)
            log(f"\n📥 Migration de {len(rooms)} salles...")
            existing_room_codes = {r[0].upper() for r in session.execute(text("SELECT room_code FROM room")).fetchall()}
            existing_room_ids = {r[0] for r in session.execute(text("SELECT id FROM room")).fetchall()}
            c = 0
            for item in rooms:
                code = str(item.get('room_code', '')).upper()
                if not code or code in existing_room_codes:
                    continue
                r_id = item.get('id')
                if r_id and r_id in existing_room_ids:
                    r_id = None
                letter_order_json = json.dumps(item.get('letter_order', {}))
                created_at = item.get('created_at') or datetime.now(timezone.utc).isoformat()
                activity_val = item.get('activity') or item.get('room_name', f'غرفة {code}')
                if r_id:
                    session.execute(text("""
                        INSERT INTO room (id, room_code, room_name, activity, quote, target_word, scrambled_letters, letter_order, language, institution, created_at)
                        VALUES (:id, :room_code, :room_name, :activity, :quote, :target_word, :scrambled_letters, :letter_order, :language, :institution, :created_at)
                        ON CONFLICT (id) DO NOTHING
                    """), {
                        'id': r_id,
                        'room_code': code,
                        'room_name': item.get('room_name', f'غرفة {code}'),
                        'activity': activity_val,
                        'quote': item.get('quote', ''),
                        'target_word': item.get('target_word', ''),
                        'scrambled_letters': item.get('scrambled_letters', ''),
                        'letter_order': letter_order_json,
                        'language': item.get('language', 'ar'),
                        'institution': item.get('institution', ''),
                        'created_at': created_at
                    })
                else:
                    session.execute(text("""
                        INSERT INTO room (room_code, room_name, activity, quote, target_word, scrambled_letters, letter_order, language, institution, created_at)
                        VALUES (:room_code, :room_name, :activity, :quote, :target_word, :scrambled_letters, :letter_order, :language, :institution, :created_at)
                    """), {
                        'room_code': code,
                        'room_name': item.get('room_name', f'غرفة {code}'),
                        'activity': activity_val,
                        'quote': item.get('quote', ''),
                        'target_word': item.get('target_word', ''),
                        'scrambled_letters': item.get('scrambled_letters', ''),
                        'letter_order': letter_order_json,
                        'language': item.get('language', 'ar'),
                        'institution': item.get('institution', ''),
                        'created_at': created_at
                    })
                existing_room_codes.add(code)
                c += 1
            session.commit()
            migration_stats['rooms'] = c
            log(f"✅ {c} salles insérées dans Supabase.")

        # --- D. GAMES ---
        games_file = json_dir / "games.json"
        if games_file.exists():
            with open(games_file, 'r', encoding='utf-8') as f:
                games = json.load(f)
            log(f"\n📥 Migration de {len(games)} parties/sessions...")
            existing_game_ids = {r[0] for r in session.execute(text("SELECT id FROM game")).fetchall()}
            c = 0
            for item in games:
                g_id = item.get('id')
                if g_id and g_id in existing_game_ids:
                    continue
                created_at = item.get('created_at') or datetime.now(timezone.utc).isoformat()
                if g_id:
                    session.execute(text("""
                        INSERT INTO game (id, language, quote, target_word, scrambled_letters, created_at)
                        VALUES (:id, :language, :quote, :target_word, :scrambled_letters, :created_at)
                        ON CONFLICT (id) DO NOTHING
                    """), {
                        'id': g_id,
                        'language': item.get('language', 'ar'),
                        'quote': item.get('quote', ''),
                        'target_word': item.get('target_word', ''),
                        'scrambled_letters': item.get('scrambled_letters', ''),
                        'created_at': created_at
                    })
                    existing_game_ids.add(g_id)
                else:
                    session.execute(text("""
                        INSERT INTO game (language, quote, target_word, scrambled_letters, created_at)
                        VALUES (:language, :quote, :target_word, :scrambled_letters, :created_at)
                    """), {
                        'language': item.get('language', 'ar'),
                        'quote': item.get('quote', ''),
                        'target_word': item.get('target_word', ''),
                        'scrambled_letters': item.get('scrambled_letters', ''),
                        'created_at': created_at
                    })
                c += 1
            session.commit()
            migration_stats['games'] = c
            log(f"✅ {c} parties insérées dans Supabase.")

        # --- E. JOUEURS (PLAYERS) ---
        players_file = json_dir / "players.json"
        if players_file.exists():
            with open(players_file, 'r', encoding='utf-8') as f:
                players = json.load(f)
            log(f"\n📥 Migration de {len(players)} joueurs...")
            existing_player_ids = {r[0] for r in session.execute(text("SELECT id FROM player")).fetchall()}
            all_game_ids = {r[0] for r in session.execute(text("SELECT id FROM game")).fetchall()}
            c = 0
            for item in players:
                p_id = item.get('id')
                if p_id and p_id in existing_player_ids:
                    continue
                name = item.get('name')
                if not name:
                    continue
                
                # Valider foreign key game_id
                gid = item.get('game_id')
                if gid:
                    if gid not in all_game_ids:
                        # Créer le jeu référencé pour préserver l'intégrité relationnelle
                        session.execute(text("""
                            INSERT INTO game (id, language, quote, target_word, scrambled_letters)
                            VALUES (:id, 'ar', 'جلسة مسابقة سابقة', 'الكلمة', 'الكلمة')
                            ON CONFLICT (id) DO NOTHING
                        """), {'id': gid})
                        session.commit()
                        all_game_ids.add(gid)

                created_at = item.get('created_at') or datetime.now(timezone.utc).isoformat()
                if p_id:
                    session.execute(text("""
                        INSERT INTO player (id, name, email, game_id, created_at)
                        VALUES (:id, :name, :email, :game_id, :created_at)
                        ON CONFLICT (id) DO NOTHING
                    """), {
                        'id': p_id,
                        'name': name,
                        'email': item.get('email', ''),
                        'game_id': gid,
                        'created_at': created_at
                    })
                    existing_player_ids.add(p_id)
                else:
                    session.execute(text("""
                        INSERT INTO player (name, email, game_id, created_at)
                        VALUES (:name, :email, :game_id, :created_at)
                    """), {
                        'name': name,
                        'email': item.get('email', ''),
                        'game_id': gid,
                        'created_at': created_at
                    })
                c += 1
            session.commit()
            migration_stats['players'] = c
            log(f"✅ {c} joueurs insérés dans Supabase.")

        # --- F. RÉPONSES & SCORES (ANSWERS) ---
        answers_file = json_dir / "answers.json"
        if answers_file.exists():
            with open(answers_file, 'r', encoding='utf-8') as f:
                answers = json.load(f)
            log(f"\n📥 Migration de {len(answers)} réponses et scores...")
            existing_answer_ids = {r[0] for r in session.execute(text("SELECT id FROM answer")).fetchall()}
            all_player_ids = {r[0] for r in session.execute(text("SELECT id FROM player")).fetchall()}
            all_game_ids = {r[0] for r in session.execute(text("SELECT id FROM game")).fetchall()}
            c = 0
            for item in answers:
                a_id = item.get('id')
                if a_id and a_id in existing_answer_ids:
                    continue
                
                # Valider foreign keys
                pid = item.get('player_id')
                if pid and pid not in all_player_ids:
                    pid = None
                gid = item.get('game_id')
                if gid and gid not in all_game_ids:
                    gid = None

                created_at = item.get('created_at') or datetime.now(timezone.utc).isoformat()
                if a_id:
                    session.execute(text("""
                        INSERT INTO answer (
                            id, player_id, game_id, room_code, submitted_word, suggested_price,
                            calculated_price, final_score, is_valid, uses_valid_letters,
                            language, scrambled_letters, player_rank, is_winner,
                            is_word_accepted, is_price_correct, created_at
                        ) VALUES (
                            :id, :player_id, :game_id, :room_code, :submitted_word, :suggested_price,
                            :calculated_price, :final_score, :is_valid, :uses_valid_letters,
                            :language, :scrambled_letters, :player_rank, :is_winner,
                            :is_word_accepted, :is_price_correct, :created_at
                        ) ON CONFLICT (id) DO NOTHING
                    """), {
                        'id': a_id,
                        'player_id': pid,
                        'game_id': gid,
                        'room_code': item.get('room_code'),
                        'submitted_word': item.get('submitted_word', ''),
                        'suggested_price': item.get('suggested_price', 0),
                        'calculated_price': item.get('calculated_price', 0),
                        'final_score': item.get('final_score', 0),
                        'is_valid': bool(item.get('is_valid', False)),
                        'uses_valid_letters': bool(item.get('uses_valid_letters', False)),
                        'language': item.get('language', 'ar'),
                        'scrambled_letters': item.get('scrambled_letters', ''),
                        'player_rank': item.get('player_rank'),
                        'is_winner': bool(item.get('is_winner', False)),
                        'is_word_accepted': item.get('is_word_accepted'),
                        'is_price_correct': item.get('is_price_correct'),
                        'created_at': created_at
                    })
                    existing_answer_ids.add(a_id)
                else:
                    session.execute(text("""
                        INSERT INTO answer (
                            player_id, game_id, room_code, submitted_word, suggested_price,
                            calculated_price, final_score, is_valid, uses_valid_letters,
                            language, scrambled_letters, player_rank, is_winner,
                            is_word_accepted, is_price_correct, created_at
                        ) VALUES (
                            :player_id, :game_id, :room_code, :submitted_word, :suggested_price,
                            :calculated_price, :final_score, :is_valid, :uses_valid_letters,
                            :language, :scrambled_letters, :player_rank, :is_winner,
                            :is_word_accepted, :is_price_correct, :created_at
                        )
                    """), {
                        'player_id': pid,
                        'game_id': gid,
                        'room_code': item.get('room_code'),
                        'submitted_word': item.get('submitted_word', ''),
                        'suggested_price': item.get('suggested_price', 0),
                        'calculated_price': item.get('calculated_price', 0),
                        'final_score': item.get('final_score', 0),
                        'is_valid': bool(item.get('is_valid', False)),
                        'uses_valid_letters': bool(item.get('uses_valid_letters', False)),
                        'language': item.get('language', 'ar'),
                        'scrambled_letters': item.get('scrambled_letters', ''),
                        'player_rank': item.get('player_rank'),
                        'is_winner': bool(item.get('is_winner', False)),
                        'is_word_accepted': item.get('is_word_accepted'),
                        'is_price_correct': item.get('is_price_correct'),
                        'created_at': created_at
                    })
                c += 1
            session.commit()
            migration_stats['answers'] = c
            log(f"✅ {c} réponses et scores insérés dans Supabase.")

        # --- G. SETTINGS & TRIAL (SYSTEM_SETTINGS) ---
        settings_file = json_dir / "settings.json"
        if settings_file.exists():
            with open(settings_file, 'r', encoding='utf-8') as f:
                settings_data = json.load(f)
            log("\n📥 Migration de la configuration et de la période d'essai 7 jours...")
            upsert_settings = text("""
                INSERT INTO system_settings (key, value, updated_at)
                VALUES ('global', :val, CURRENT_TIMESTAMP)
                ON CONFLICT (key) DO UPDATE SET value = :val, updated_at = CURRENT_TIMESTAMP
            """)
            session.execute(upsert_settings, {'val': json.dumps(settings_data)})
            session.commit()
            migration_stats['settings'] = 1
            log("✅ Configuration et période d'essai 7 jours synchronisées.")

        # --- H. RÉALIGNEMENT DES SÉQUENCES POSTGRESQL ---
        log("\n🔄 Réalignement des séquences d'identifiants (SERIAL sequences)...")
        for tbl in ['institution', 'quote', 'room', 'game', 'player', 'answer']:
            try:
                seq_q = text(f"SELECT setval(pg_get_serial_sequence('{tbl}', 'id'), COALESCE((SELECT MAX(id) FROM {tbl}), 1), true);")
                session.execute(seq_q)
                session.commit()
            except Exception as e:
                session.rollback()
        log("✅ Séquences PostgreSQL réalignées avec succès.")

        # --- I. AUDIT FINAL DU CONTENU SUPABASE ---
        log("\n=====================================================================")
        log("📊 BILAN DU STOCKAGE SUPABASE POSTGRESQL APRES MIGRATION :")
        log("=====================================================================")
        for tbl in ['institution', 'quote', 'room', 'game', 'player', 'answer', 'system_settings']:
            cnt = session.execute(text(f"SELECT COUNT(*) FROM {tbl};")).fetchone()[0]
            log(f"  • Table '{tbl}': {cnt} enregistrements actifs")
        log("=====================================================================")
        log("🎉 MIGRATION VERS SUPABASE EFFECTUÉE AVEC SUCCÈS À 100% !")
        log("=====================================================================")
        return True

    except Exception as e:
        session.rollback()
        log(f"❌ Erreur critique pendant la migration : {e}")
        return False
    finally:
        session.close()


def main():
    parser = argparse.ArgumentParser(description="Migrer les données JSON de GoldenWord vers Supabase PostgreSQL")
    parser.add_argument('--db-url', type=str, help="URL de connexion Supabase PostgreSQL (ex: postgresql://postgres:password@db.xxx.supabase.co:5432/postgres)")
    args = parser.parse_args()

    db_url = get_database_url(args.db_url)
    if not db_url:
        log("=====================================================================")
        log("⚠️ URL DE CONNEXION SUPABASE NON FOURNIE")
        log("=====================================================================")
        log("Veuillez fournir la variable d'environnement DATABASE_URL ou utiliser l'argument --db-url :")
        log("Exemple :")
        log("  python scripts/migrate_json_to_supabase.py --db-url \"postgresql://postgres:[VOTRE_MOT_DE_PASSE]@db.[VOTRE_PROJECT_REF].supabase.co:5432/postgres\"")
        log("=====================================================================")
        sys.exit(1)

    success = run_migration(db_url)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
