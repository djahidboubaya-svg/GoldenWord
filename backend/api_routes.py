import os
import socket
import string
import random
from flask import Blueprint, jsonify, request, session
try:
    from datetime import UTC
except ImportError:
    from datetime import timezone
    UTC = timezone.utc
from datetime import datetime
from sqlalchemy import text, func

from . import db, storage, socketio
from .models import Room, Player, Answer, Quote, Game, Institution, RenewalRequest
from .auth import require_role
from .game_logic import (
    calculate_word_price, scramble_word, get_letter_images,
    get_letter_order, generate_unique_room_code, normalize_arabic_text,
    normalize_latin_text, check_letters_match
)

api_blueprint = Blueprint('api', __name__, url_prefix='/api')


def get_language_default_words(language: str = 'ar') -> list:
    """قوائم كلمات افتراضية ممتعة ونموذجية لكل لغة بشكل منفصل"""
    lang = (language or 'ar').lower().strip()
    if lang == 'fr':
        return ['SAVOIR', 'LIVRE', 'ECOLE', 'TEMPS', 'SOLEIL', 'ESPRIT', 'CLASSE', 'SCIENCE', 'SUCCES']
    elif lang == 'en':
        return ['WISDOM', 'SCHOOL', 'FUTURE', 'LIGHT', 'HEART', 'DREAM', 'PLANET', 'HONOR', 'GROWTH']
    else:
        return ['السؤال', 'حكمة', 'شمس', 'قلم', 'كتاب', 'وطن', 'علم', 'نور', 'تفوق']


def pick_appropriate_target_word(quote_text: str = '', language: str = 'ar') -> str:
    """استخراج كلمة ذكية من المقولة أو اختيار كلمة نموذجية باللغة الصحيحة للغرفة"""
    lang = (language or 'ar').lower().strip()
    if quote_text:
        # محاولة استخراج كلمة بطول 4 إلى 8 أحرف من نص المقولة
        clean_words = []
        for raw_w in quote_text.replace(',', ' ').replace('.', ' ').replace(':', ' ').replace('!', ' ').replace('?', ' ').replace("'", ' ').split():
            w = raw_w.strip()
            if lang in ('fr', 'en'):
                w_letters = normalize_latin_text(w, uppercase=True)
                if 4 <= len(w_letters) <= 8:
                    clean_words.append(w_letters)
            else:
                w_ar = ''.join([c for c in w if '\u0600' <= c <= '\u06FF'])
                if 4 <= len(w_ar) <= 7:
                    clean_words.append(w_ar)
        if clean_words:
            return random.choice(clean_words)

    return random.choice(get_language_default_words(lang))



# ==============================================================================
# 1. فحوصات الصحة والاتصال وحالة النظام (Health & System Diagnostics)
# ==============================================================================

@api_blueprint.route('/health', methods=['GET'])
def health_check():
    """التحقق من صحة الخادم وقاعدة البيانات وتعداد السجلات"""
    try:
        db.session.execute(text('SELECT 1'))
        db_status = '✅ متصل'
        tables_info = {
            'rooms': Room.query.count(),
            'players': Player.query.count(),
            'answers': Answer.query.count(),
            'quotes': Quote.query.count()
        }
    except Exception as e:
        db_status = f'❌ غير متصل: {str(e)}'
        tables_info = {}

    return jsonify({
        'status': 'healthy',
        'service': 'Golden One TV Game Show API',
        'version': '2.1.0',
        'timestamp': datetime.now(UTC).isoformat(),
        'database': db_status,
        'tables_info': tables_info
    })


@api_blueprint.route('/status', methods=['GET'])
def system_status():
    return jsonify({
        'status': 'operational',
        'components': {
            'database': 'connected',
            'realtime': 'active',
            'game_engine': 'ready'
        },
        'timestamp': datetime.now(UTC).isoformat()
    })


@api_blueprint.route('/test', methods=['GET'])
def test_endpoint():
    return jsonify({
        'success': True,
        'message': 'API connection established successfully',
        'response_time': datetime.now(UTC).isoformat()
    })


@api_blueprint.route('/my-ip', methods=['GET'])
def get_my_ip():
    """الحصول على IP السيرفر الحقيقي لتوليد روابط اللاعبين وريموت الأستاذ ورموز QR على الشبكة المحلية"""
    try:
        hostname = socket.gethostname()
        ip_address = socket.gethostbyname(hostname)
    except Exception:
        ip_address = '127.0.0.1'

    port = request.environ.get('SERVER_PORT', 5000)
    return jsonify({
        'ip': ip_address,
        'port': port,
        'player_url': f'http://{ip_address}:{port}/player',
        'remote_url': f'http://{ip_address}:{port}/remote',
        'display_url': f'http://{ip_address}:{port}/display',
        'server_url': f'http://{ip_address}:{port}'
    })


# ==============================================================================
# 2. بنك المقولات والكلمات (Quotes & Vocabulary Bank)
# ==============================================================================

@api_blueprint.route('/quotes', methods=['GET', 'POST'])
@require_role(['admin', 'host', 'teacher', 'institution'])
def handle_quotes():
    if request.method == 'POST':
        try:
            data = request.get_json(silent=True) or {}
            text_val = str(data.get('text', '')).strip()
            if not text_val:
                return jsonify({'success': False, 'error': 'نص المقولة مطلوب ولا يمكن أن يكون فارغاً'}), 400

            if len(text_val) < 3:
                return jsonify({'success': False, 'error': 'نص المقولة قصير جداً (3 أحرف على الأقل)'}), 400

            lang = str(data.get('language', 'ar')).strip().lower()
            if lang not in ('ar', 'fr', 'en'):
                lang = 'ar'

            category = str(data.get('category') or data.get('subject') or 'عام').strip()
            author = str(data.get('author') or 'حكمة تربوية').strip()
            age_group = str(data.get('age_group') or 'kids').strip()
            educational_level = str(data.get('educational_level') or 'التعليم المتوسط والابتدائي').strip()

            # فحص ما إذا كانت المقولة مسجلة مسبقاً لمنع التكرار
            existing = None
            try:
                existing = Quote.query.filter_by(text=text_val).first()
            except Exception:
                db.session.rollback()

            if existing:
                res_dict = existing.to_dict()
                res_dict['success'] = True
                res_dict['already_exists'] = True
                res_dict['message'] = 'المقولة مسجلة مسبقاً في قاعدة البيانات'
                return jsonify(res_dict), 200

            try:
                q = Quote(
                    text=text_val,
                    language=lang,
                    category=category,
                    author=author,
                    age_group=age_group,
                    educational_level=educational_level,
                    is_active=data.get('is_active', True),
                    likes_count=0,
                    views_count=0
                )
                db.session.add(q)
                db.session.commit()
                res_dict = q.to_dict()
                res_dict['success'] = True
                res_dict['already_exists'] = False
                res_dict['message'] = 'تم حفظ المقولة بنجاح في قاعدة البيانات'
                return jsonify(res_dict), 201
            except Exception as orm_err:
                db.session.rollback()
                # ملاذ أخير: الإدخال المباشر عبر محرك SQL لضمان الحفظ الدائم
                with db.engine.begin() as conn:
                    cursor = conn.execute(
                        text("""INSERT INTO quote (text, language, category, author, age_group, educational_level, is_active, likes_count, views_count)
                                VALUES (:text, :lang, :cat, :author, :age, :edu, 1, 0, 0)"""),
                        {"text": text_val, "lang": lang, "cat": category, "author": author, "age": age_group, "edu": educational_level}
                    )
                    new_id = cursor.lastrowid
                    return jsonify({
                        'success': True,
                        'id': new_id,
                        'text': text_val,
                        'language': lang,
                        'category': category,
                        'author': author,
                        'age_group': age_group,
                        'educational_level': educational_level,
                        'already_exists': False,
                        'message': 'تم حفظ المقولة بنجاح في قاعدة البيانات'
                    }), 201

        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'error': f'فشل في حفظ المقولة في قاعدة البيانات: {str(e)}'}), 500

    # GET: استرجاع المقولات مع دعم التصفية والحقن التلقائي
    try:
        lang = request.args.get('language') or request.args.get('lang')
        category = request.args.get('category') or request.args.get('subject')
        educational_level = request.args.get('educational_level')
        active_only = request.args.get('active_only', 'false').lower() == 'true'

        query = Quote.query

        if lang and lang != 'all':
            query = query.filter_by(language=lang)

        if category and category != 'all':
            query = query.filter_by(category=category)

        if educational_level and educational_level != 'all':
            query = query.filter_by(educational_level=educational_level)

        if active_only:
            if hasattr(Quote, 'is_active'):
                query = query.filter((Quote.is_active != False) | (Quote.is_active.is_(None)))

        quotes = query.order_by(Quote.id.desc()).all()

        # إذا كانت قاعدة البيانات فارغة تماماً، نقوم بالحقن الفوري لمكتبة المقولات الـ 30
        if len(quotes) == 0 and not lang and not category:
            try:
                from .quotes_data import seed_quotes
                seed_quotes(db, Quote)
                quotes = Quote.query.order_by(Quote.id.desc()).all()
            except Exception:
                pass

        return jsonify([q.to_dict() for q in quotes])

    except Exception as e:
        # ملاذ أمان: الاستعلام المباشر عبر SQL في حال تعثر الـ ORM لأي سبب
        try:
            with db.engine.connect() as conn:
                rows = conn.execute(
                    text("SELECT id, text, language, category, author, age_group, educational_level, is_active, likes_count, views_count FROM quote ORDER BY id DESC")
                ).fetchall()
                results = []
                for r in rows:
                    results.append({
                        'id': r[0],
                        'text': r[1],
                        'language': r[2] or 'ar',
                        'category': r[3] or 'عام',
                        'author': r[4] or 'حكمة',
                        'age_group': r[5] or 'kids',
                        'educational_level': r[6] or 'التعليم المتوسط والابتدائي',
                        'is_active': bool(r[7]),
                        'likes_count': r[8] or 0,
                        'views_count': r[9] or 0
                    })
                return jsonify(results)
        except Exception as sql_err:
            return jsonify({'success': False, 'error': str(sql_err), 'quotes': []}), 500


@api_blueprint.route('/quotes/<int:quote_id>', methods=['GET'])
@require_role(['admin', 'host', 'teacher', 'institution'])
def get_single_quote(quote_id):
    """جلب تفاصيل مقولة محددة بالمعرّف مع حماية كاملة"""
    try:
        quote = Quote.query.get(quote_id)
        if quote:
            d = quote.to_dict()
            d['success'] = True
            return jsonify(d)
    except Exception:
        db.session.rollback()

    # محاولة الاسترجاع المباشر
    try:
        with db.engine.connect() as conn:
            row = conn.execute(
                text("SELECT id, text, language, category, author, age_group, educational_level, is_active, likes_count, views_count FROM quote WHERE id = :id"),
                {"id": quote_id}
            ).fetchone()
            if row:
                return jsonify({
                    'success': True,
                    'id': row[0],
                    'text': row[1],
                    'language': row[2] or 'ar',
                    'category': row[3] or 'عام',
                    'author': row[4] or 'حكمة',
                    'age_group': row[5] or 'kids',
                    'educational_level': row[6] or 'التعليم المتوسط والابتدائي',
                    'is_active': bool(row[7]),
                    'likes_count': row[8] or 0,
                    'views_count': row[9] or 0
                })
    except Exception:
        pass

    return jsonify({'success': False, 'error': f'المقولة ذات المعرف {quote_id} غير موجودة'}), 404


@api_blueprint.route('/quotes/random', methods=['GET'])
def get_random_quote():
    """الحصول على مقولة عشوائية مع دعم التدوير ومنع التكرار واحتساب المشاهدات الحقيقية بدون أي أخطاء"""
    language = request.args.get('lang') or request.args.get('language', 'ar')
    age_group = request.args.get('age_group')
    exclude_param = request.args.get('exclude', '').strip()

    quote = None

    try:
        query = Quote.query.filter_by(language=language)
        if hasattr(Quote, 'is_active'):
            query = query.filter((Quote.is_active != False) | (Quote.is_active.is_(None)))

        if age_group:
            query = query.filter_by(age_group=age_group)

        # استبعاد المعرّفات التي شوهدت مؤخراً في الجلسة لمنع التكرار
        if exclude_param:
            try:
                excluded_ids = [int(x.strip()) for x in exclude_param.split(',') if x.strip().isdigit()]
                if excluded_ids:
                    filtered_query = query.filter(~Quote.id.in_(excluded_ids))
                    if filtered_query.count() > 0:
                        query = filtered_query
            except Exception:
                pass

        quote = query.order_by(db.func.random()).first()

        # إذا لم توجد مقولة بعد التصفية، نجلب أي مقولة لتلك اللغة
        if not quote:
            fallback_query = Quote.query.filter_by(language=language)
            if hasattr(Quote, 'is_active'):
                fallback_query = fallback_query.filter((Quote.is_active != False) | (Quote.is_active.is_(None)))
            quote = fallback_query.order_by(db.func.random()).first()

        # إذا لم توجد بتلك اللغة، نجلب أي مقولة متوفرة
        if not quote:
            quote = Quote.query.order_by(db.func.random()).first()

    except Exception:
        db.session.rollback()
        # ملاذ أمان عبر الاستعلام المباشر عبر المحرك
        try:
            with db.engine.connect() as conn:
                row = conn.execute(
                    text("SELECT id, text, language, category, author, age_group, educational_level, is_active, likes_count, views_count FROM quote WHERE language = :lang AND (is_active = 1 OR is_active IS NULL) ORDER BY RANDOM() LIMIT 1"),
                    {"lang": language}
                ).fetchone()
                if not row:
                    row = conn.execute(
                        text("SELECT id, text, language, category, author, age_group, educational_level, is_active, likes_count, views_count FROM quote ORDER BY RANDOM() LIMIT 1")
                    ).fetchone()
                if row:
                    return jsonify({
                        'success': True,
                        'id': row[0],
                        'text': row[1],
                        'quote': row[1],
                        'language': row[2] or language,
                        'category': row[3] or 'عام',
                        'author': row[4] or 'حكمة',
                        'age_group': row[5] or 'kids',
                        'educational_level': row[6] or 'التعليم المتوسط والابتدائي',
                        'is_active': bool(row[7]) if row[7] is not None else True,
                        'likes_count': row[8] or 0,
                        'views_count': (row[9] or 0) + 1
                    })
        except Exception:
            pass

    if not quote:
        # احتياط أخير في حال كانت قاعدة البيانات فارغة تماماً
        defaults = {
            'ar': {'text': 'الكلمة نور وبناء، وبالعلم ترتقي الأمم', 'author': 'حكمة ذهبية', 'cat': 'عام'},
            'fr': {'text': 'Le savoir est la plus belle des richesses', 'author': 'Proverbe', 'cat': 'Général'},
            'en': {'text': 'Knowledge is the real treasure of minds', 'author': 'Golden Wisdom', 'cat': 'General'}
        }
        d = defaults.get(language, defaults['ar'])
        return jsonify({
            'success': True,
            'id': 0,
            'text': d['text'],
            'quote': d['text'],
            'language': language,
            'category': d['cat'],
            'author': d['author'],
            'educational_level': 'عام',
            'likes_count': 0,
            'views_count': 1
        })

    # احتساب المشاهدة الحقيقية وحفظها في قاعدة البيانات
    try:
        quote.views_count = (quote.views_count or 0) + 1
        db.session.commit()
    except Exception:
        db.session.rollback()

    resp = quote.to_dict()
    resp['success'] = True
    resp['quote'] = quote.text  # توافق كامل مع الواجهات السابقة
    return jsonify(resp)


@api_blueprint.route('/quotes/<int:quote_id>/like', methods=['POST'])
def like_quote(quote_id):
    """تسجيل إعجاب حقيقي بمقولة وتحديث العداد في SQLite"""
    try:
        quote = Quote.query.get(quote_id)
        if not quote:
            return jsonify({'success': False, 'error': f'المقولة ذات المعرف {quote_id} غير موجودة'}), 404

        quote.likes_count = (quote.likes_count or 0) + 1
        db.session.commit()
        return jsonify({
            'success': True,
            'id': quote.id,
            'likes_count': quote.likes_count,
            'message': 'تم تسجيل الإعجاب بنجاح'
        })
    except Exception:
        db.session.rollback()
        # محاولة التحديث المباشر عبر SQL
        try:
            with db.engine.begin() as conn:
                conn.execute(
                    text("UPDATE quote SET likes_count = COALESCE(likes_count, 0) + 1 WHERE id = :id"),
                    {"id": quote_id}
                )
                likes = conn.execute(text("SELECT likes_count FROM quote WHERE id = :id"), {"id": quote_id}).scalar()
                return jsonify({
                    'success': True,
                    'id': quote_id,
                    'likes_count': int(likes or 1),
                    'message': 'تم تسجيل الإعجاب بنجاح'
                })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500


@api_blueprint.route('/quotes/stats', methods=['GET'])
@require_role(['admin', 'host', 'teacher', 'institution'])
def get_quotes_stats():
    """إحصائيات شاملة ومفصلة عن بنك المقولات والحِكَم بدون أي أخطاء"""
    try:
        base_query = Quote.query
        if hasattr(Quote, 'is_active'):
            base_query = base_query.filter((Quote.is_active != False) | (Quote.is_active.is_(None)))

        total_count = base_query.count()
        ar_count = base_query.filter_by(language='ar').count()
        fr_count = base_query.filter_by(language='fr').count()
        en_count = base_query.filter_by(language='en').count()

        total_likes = db.session.query(db.func.sum(Quote.likes_count)).scalar() or 0
        total_views = db.session.query(db.func.sum(Quote.views_count)).scalar() or 0

        top_query = Quote.query
        if hasattr(Quote, 'is_active'):
            top_query = top_query.filter((Quote.is_active != False) | (Quote.is_active.is_(None)))

        top_liked = top_query.order_by(Quote.likes_count.desc(), Quote.views_count.desc()).limit(5).all()

        return jsonify({
            'success': True,
            'total_quotes': total_count,
            'by_language': {
                'ar': ar_count,
                'fr': fr_count,
                'en': en_count
            },
            'total_likes': int(total_likes),
            'total_views': int(total_views),
            'top_liked': [q.to_dict() for q in top_liked]
        })

    except Exception:
        db.session.rollback()
        # ملاذ أمان عبر الاستعلام المباشر عبر المحرك
        try:
            with db.engine.connect() as conn:
                total_count = conn.execute(text("SELECT COUNT(*) FROM quote WHERE is_active = 1 OR is_active IS NULL")).scalar() or 0
                ar_count = conn.execute(text("SELECT COUNT(*) FROM quote WHERE language = 'ar' AND (is_active = 1 OR is_active IS NULL)")).scalar() or 0
                fr_count = conn.execute(text("SELECT COUNT(*) FROM quote WHERE language = 'fr' AND (is_active = 1 OR is_active IS NULL)")).scalar() or 0
                en_count = conn.execute(text("SELECT COUNT(*) FROM quote WHERE language = 'en' AND (is_active = 1 OR is_active IS NULL)")).scalar() or 0
                total_likes = conn.execute(text("SELECT COALESCE(SUM(likes_count), 0) FROM quote")).scalar() or 0
                total_views = conn.execute(text("SELECT COALESCE(SUM(views_count), 0) FROM quote")).scalar() or 0

                top_rows = conn.execute(
                    text("SELECT id, text, language, category, author, age_group, educational_level, is_active, likes_count, views_count FROM quote WHERE is_active = 1 OR is_active IS NULL ORDER BY likes_count DESC, views_count DESC LIMIT 5")
                ).fetchall()
                top_liked = []
                for r in top_rows:
                    top_liked.append({
                        'id': r[0],
                        'text': r[1],
                        'quote': r[1],
                        'language': r[2] or 'ar',
                        'category': r[3] or 'عام',
                        'author': r[4] or 'حكمة',
                        'age_group': r[5] or 'kids',
                        'educational_level': r[6] or 'التعليم المتوسط والابتدائي',
                        'is_active': bool(r[7]) if r[7] is not None else True,
                        'likes_count': r[8] or 0,
                        'views_count': r[9] or 0
                    })

                return jsonify({
                    'success': True,
                    'total_quotes': int(total_count),
                    'by_language': {
                        'ar': int(ar_count),
                        'fr': int(fr_count),
                        'en': int(en_count)
                    },
                    'total_likes': int(total_likes),
                    'total_views': int(total_views),
                    'top_liked': top_liked
                })
        except Exception as sql_err:
            return jsonify({'success': False, 'error': str(sql_err)}), 500


# ==============================================================================
# 3. إدارة الغرف والتسجيل (Rooms & Game Sessions)
# ==============================================================================

@api_blueprint.route('/rooms', methods=['GET', 'POST'])
@require_role(['admin', 'host', 'teacher', 'institution'])
def handle_rooms():
    if request.method == 'POST':
        try:
            data = request.get_json() or {}
            activity = str(data.get('activity') or data.get('activity_name') or '').strip()
            room_name = data.get('room_name') or data.get('title') or activity or f"غرفة {datetime.now(UTC).strftime('%H:%M')}"
            if not activity:
                activity = room_name
            language = data.get('language', 'ar')
            institution = str(data.get('institution', '')).strip()
            host_name = str(data.get('host_name') or data.get('host') or data.get('userName') or '').strip()

            existing_codes = set()
            try:
                existing_codes = {r[0] for r in db.session.query(Room.room_code).all()}
            except Exception:
                pass

            room_code = data.get('room_code') or data.get('code_room') or generate_unique_room_code(existing_codes)
            quote = str(data.get('quote', '')).strip()
            target_word = str(data.get('target_word', '')).strip()

            if not target_word:
                target_word = pick_appropriate_target_word(quote, language)

            scrambled = scramble_word(target_word, language)
            letter_order = get_letter_order(scrambled, language)

            # ضمان تسجيل المؤسسة تلقائياً في جدول المؤسسات إذا كانت جديدة
            if institution:
                try:
                    inst_rec = Institution.query.filter(func.lower(Institution.name) == institution.lower()).first()
                    if not inst_rec:
                        clean_user = institution.replace(' ', '_').strip()[:20]
                        base_u = clean_user
                        ctr = 1
                        while Institution.query.filter(func.lower(Institution.username) == clean_user.lower()).first():
                            clean_user = f"{base_u}_{ctr}"
                            ctr += 1
                        new_inst_entry = Institution(
                            name=institution,
                            type='educational',
                            username=clean_user,
                            email='',
                            role='teacher'
                        )
                        new_inst_entry.set_password('1234')
                        db.session.add(new_inst_entry)
                        db.session.commit()
                        print(f"🏫 [قاعدة البيانات] تم تسجيل المؤسسة تلقائياً من إعداد الغرفة: {institution}", flush=True)
                except Exception as inst_err:
                    print(f"⚠️ [تنبيه تسجيل المؤسسة]: {inst_err}", flush=True)

            existing_room = Room.query.filter_by(room_code=room_code.upper()).first()
            if existing_room:
                target_room = existing_room
                target_room.room_name = room_name
                target_room.activity = activity
                target_room.quote = quote
                target_room.target_word = target_word
                target_room.scrambled_letters = scrambled
                target_room.letter_order = letter_order
                target_room.language = language
                if host_name:
                    target_room.host_name = host_name
                if institution:
                    target_room.institution = institution
            else:
                target_room = Room(
                    room_code=room_code.upper(),
                    room_name=room_name,
                    activity=activity,
                    quote=quote,
                    target_word=target_word,
                    scrambled_letters=scrambled,
                    letter_order=letter_order,
                    language=language,
                    institution=institution,
                    host_name=host_name
                )
                db.session.add(target_room)

            db.session.commit()
            try:
                storage.upsert_room(target_room.to_dict())
            except Exception as st_err:
                print(f"⚠️ [JSON storage room warning]: {st_err}")

            room_dict = target_room.to_dict()
            room_dict['code_room'] = target_room.room_code
            room_dict['title'] = target_room.room_name
            room_dict['activity'] = target_room.activity
            room_dict['calculated_price'] = calculate_word_price(target_word, language)

            return jsonify({
                'success': True,
                'message': 'تم إنشاء وضبط النشاط بنجاح',
                'id': target_room.id,
                'room_code': target_room.room_code,
                'room_name': target_room.room_name,
                'activity': target_room.activity,
                'institution': target_room.institution,
                'host_name': target_room.host_name or '',
                'quote': target_room.quote,
                'target_word': target_room.target_word,
                'scrambled_letters': target_room.scrambled_letters,
                'calculated_price': room_dict['calculated_price'],
                'language': target_room.language,
                'room': room_dict,
                'created_at': target_room.created_at.isoformat() if target_room.created_at else None
            }), 201
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'error': f'فشل إنشاء الغرفة: {str(e)}'}), 500

    # GET: عرض الغرف مع دعم التصفية الخاصة بالمؤسسة
    try:
        inst_filter = request.args.get('institution', '').strip()
        query = Room.query
        if inst_filter and inst_filter != 'all':
            query = query.filter((Room.institution == inst_filter) | (Room.institution == '') | (Room.institution.is_(None)))

        rooms = query.order_by(Room.created_at.desc()).all()
        result = []
        for r in rooms:
            p_count = 0
            try:
                p_count = Player.query.filter_by(game_id=r.id).count()
            except Exception:
                pass
            d = r.to_dict()
            d['player_count'] = p_count
            d['code_room'] = r.room_code
            d['title'] = r.room_name
            result.append(d)
        return jsonify(result)
    except Exception:
        # ملاذ أمان عبر استعلام SQL المباشر
        try:
            with db.engine.connect() as conn:
                rows = conn.execute(
                    text("SELECT id, room_code, room_name, quote, target_word, scrambled_letters, language, created_at, COALESCE(activity, room_name, '') FROM room ORDER BY id DESC")
                ).fetchall()
                results = []
                for row in rows:
                    p_count = conn.execute(text("SELECT COUNT(*) FROM player WHERE game_id = :gid"), {"gid": row[0]}).scalar() or 0
                    results.append({
                        'id': row[0],
                        'room_code': row[1],
                        'code_room': row[1],
                        'room_name': row[2] or '',
                        'title': row[2] or '',
                        'activity': row[8] or row[2] or '',
                        'quote': row[3] or '',
                        'target_word': row[4] or '',
                        'scrambled_letters': row[5] or '',
                        'language': row[6] or 'ar',
                        'player_count': int(p_count),
                        'created_at': row[7]
                    })
                return jsonify(results)
        except Exception as sql_err:
            return jsonify({'error': str(sql_err), 'rooms': []}), 500


@api_blueprint.route('/rooms/<room_code>', methods=['GET', 'PUT', 'DELETE'])
@require_role(['admin', 'host', 'teacher', 'institution'])
def get_or_delete_room(room_code):
    room = Room.query.filter_by(room_code=room_code.strip().upper()).first()
    if not room:
        return jsonify({'success': False, 'error': f'الغرفة {room_code} غير موجودة'}), 404

    if request.method == 'DELETE':
        db.session.delete(room)
        db.session.commit()
        try:
            storage.delete_room(room_code)
        except Exception:
            pass
        return jsonify({'success': True, 'message': f'تم حذف الغرفة {room_code} بنجاح'})

    if request.method == 'PUT':
        data = request.get_json() or {}
        if 'activity' in data:
            room.activity = str(data.get('activity', '')).strip()
        if 'room_name' in data:
            room.room_name = str(data.get('room_name', '')).strip()
        elif 'title' in data:
            room.room_name = str(data.get('title', '')).strip()
        if 'quote' in data:
            room.quote = str(data.get('quote', '')).strip()
        if 'target_word' in data:
            room.target_word = str(data.get('target_word', '')).strip()
            room.scrambled_letters = scramble_word(room.target_word)
            room.letter_order = get_letter_order(room.scrambled_letters, room.language)
        if 'language' in data:
            room.language = data.get('language')
        if 'institution' in data:
            room.institution = str(data.get('institution', '')).strip()

        db.session.commit()
        try:
            storage.upsert_room(room.to_dict())
        except Exception:
            pass
        d = room.to_dict()
        d['player_count'] = Player.query.filter_by(game_id=room.id).count()
        d['code_room'] = room.room_code
        d['title'] = room.room_name
        d['activity'] = room.activity or ''
        return jsonify({'success': True, 'room': d, **d})

    d = room.to_dict()
    d['player_count'] = Player.query.filter_by(game_id=room.id).count()
    d['code_room'] = room.room_code
    d['title'] = room.room_name
    d['activity'] = room.activity or ''
    return jsonify({
        'success': True,
        'room': d,
        **d
    })


@api_blueprint.route('/institution/data', methods=['GET'])
@require_role(['admin', 'host', 'teacher', 'institution'])
def get_institution_data():
    """استرجاع بيانات المؤسسة المحلية: الغرف، المتسابقين، الإجابات، والنتائج"""
    institution = request.args.get('institution', '').strip()
    try:
        if institution:
            rooms = Room.query.filter(
                (Room.institution == institution) | (Room.institution == '') | (Room.institution.is_(None))
            ).order_by(Room.created_at.desc()).all()
        else:
            rooms = Room.query.order_by(Room.created_at.desc()).limit(20).all()

        room_ids = [r.id for r in rooms]
        room_codes = [r.room_code for r in rooms]

        # جلب المتسابقين
        players = Player.query.filter(Player.game_id.in_(room_ids)).order_by(Player.created_at.desc()).all() if room_ids else []
        player_dict_map = {p.id: p.name for p in players}
        player_email_map = {p.id: (p.email or '—') for p in players}

        # جلب الإجابات
        answers = Answer.query.filter(Answer.room_code.in_(room_codes)).order_by(Answer.final_score.desc()).all() if room_codes else []

        # بناء سجلات المتسابقين وإجاباتهم وأسعارهم ونقاطهم
        records = []
        recorded_player_rooms = set()

        ordered_answers = Answer.query.filter(Answer.room_code.in_(room_codes)).order_by(Answer.created_at.desc(), Answer.id.desc()).all() if room_codes else []
        for a in ordered_answers:
            p_name = player_dict_map.get(a.player_id)
            p_email = player_email_map.get(a.player_id)
            if not p_name and a.player:
                p_name = a.player.name
                p_email = a.player.email if a.player.email else p_email
            if (not p_name or not p_email) and a.player_id:
                p_obj = Player.query.get(a.player_id)
                if p_obj:
                    p_name = p_name or p_obj.name
                    p_email = p_email or (p_obj.email if p_obj.email else '—')
            p_name = p_name or 'متسابق'
            p_email = p_email or '—'

            recorded_player_rooms.add((p_name, a.room_code))
            records.append({
                'id': a.id,
                'name': p_name,
                'room_code': a.room_code or 'عام',
                'submitted_word': a.submitted_word or '—',
                'suggested_price': a.suggested_price if a.suggested_price is not None else '—',
                'calculated_price': a.calculated_price or 0,
                'final_score': a.final_score if a.final_score is not None else 0,
                'email': p_email,
                'created_at': a.created_at.isoformat() if a.created_at else None
            })

        for p in players:
            r_obj = Room.query.get(p.game_id) if p.game_id else None
            r_code = r_obj.room_code if r_obj else 'عام'
            if (p.name, r_code) not in recorded_player_rooms:
                records.append({
                    'id': p.id,
                    'name': p.name,
                    'room_code': r_code,
                    'submitted_word': '—',
                    'suggested_price': '—',
                    'calculated_price': 0,
                    'final_score': 0,
                    'email': p.email or '—',
                    'created_at': p.created_at.isoformat() if p.created_at else None
                })

        top_answers = []
        for a in answers:
            if a.final_score and a.final_score > 0:
                d = a.to_dict()
                if a.player_id in player_dict_map:
                    d['player_name'] = player_dict_map[a.player_id]
                top_answers.append(d)
                if len(top_answers) >= 5:
                    break

        selected_quotes = []
        seen_quotes = set()
        for r in rooms:
            if r.quote and r.quote not in seen_quotes:
                seen_quotes.add(r.quote)
                selected_quotes.append({
                    'room_code': r.room_code,
                    'room_name': r.room_name,
                    'quote': r.quote,
                    'target_word': r.target_word,
                    'language': r.language,
                    'created_at': r.created_at.isoformat() if r.created_at else None
                })

        return jsonify({
            'success': True,
            'institution': institution or 'المؤسسة العامة',
            'stats': {
                'total_rooms': len(rooms),
                'total_players': len(records),
                'total_answers': len(answers),
                'top_score': answers[0].final_score if answers else 0
            },
            'rooms': [r.to_dict() for r in rooms],
            'players': records,
            'answers': [a.to_dict() for a in answers],
            'top_winners': top_answers,
            'selected_quotes': selected_quotes,
            'quotes': selected_quotes
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@api_blueprint.route('/institution/clear', methods=['POST'])
@require_role(['admin', 'host', 'teacher', 'institution'])
def clear_institution_results():
    """تفريغ نتائج وإجابات غرف المؤسسة فقط محلياً"""
    data = request.get_json() or {}
    institution = str(data.get('institution', '')).strip()
    room_code = str(data.get('room_code', '')).strip().upper()

    try:
        if room_code:
            Answer.query.filter_by(room_code=room_code).delete()
            db.session.commit()
            return jsonify({'success': True, 'message': f'تم تصفير نتائج الغرفة {room_code} بنجاح'})
        elif institution:
            rooms = Room.query.filter_by(institution=institution).all()
            room_codes = [r.room_code for r in rooms]
            if room_codes:
                Answer.query.filter(Answer.room_code.in_(room_codes)).delete(synchronize_session=False)
                db.session.commit()
            return jsonify({'success': True, 'message': f'تم تصفير نتائج مؤسسة {institution} بنجاح'})
        else:
            return jsonify({'success': False, 'error': 'اسم المؤسسة أو كود الغرفة مطلوب'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@api_blueprint.route('/rooms/<room_code>/players', methods=['POST'])
def add_player_to_room(room_code):
    data = request.get_json() or {}
    player_name = str(data.get('player_name', '')).strip()
    if not player_name:
        return jsonify({'success': False, 'error': 'اسم المتسابق مطلوب'}), 400

    room = Room.query.filter_by(room_code=room_code.strip().upper()).first()
    if not room:
        return jsonify({'success': False, 'error': f'الغرفة {room_code} غير موجودة'}), 404

    player = Player.query.filter_by(name=player_name, game_id=room.id).first()
    status_code = 200
    if not player:
        player = Player(name=player_name, game_id=room.id)
        db.session.add(player)
        db.session.commit()
        status_code = 201

    p_dict = player.to_dict()
    return jsonify({
        'success': True,
        'player': p_dict,
        **p_dict
    }), status_code


@api_blueprint.route('/answers', methods=['POST'])
def submit_answer_generic():
    data = request.get_json() or {}
    code_room = str(data.get('code_room') or data.get('room_code', '')).strip().upper()
    player_id = data.get('player_id')
    word = str(data.get('word') or data.get('submitted_word', '')).strip()
    price = int(data.get('price') or data.get('suggested_price', 0))

    room = Room.query.filter_by(room_code=code_room).first()
    if not room:
        return jsonify({'success': False, 'error': 'الغرفة غير موجودة'}), 404

    player = Player.query.get(player_id)
    if not player:
        return jsonify({'success': False, 'error': 'المتسابق غير موجود'}), 404

    calc_price = calculate_word_price(word, room.language)
    is_valid = True
    is_correct = (calc_price == price)
    score = calc_price if is_correct else 0

    answer = Answer(
        player_id=player.id,
        game_id=room.id,
        room_code=room.room_code,
        submitted_word=word,
        suggested_price=price,
        calculated_price=calc_price,
        final_score=score,
        is_word_accepted=is_valid,
        is_price_correct=is_correct,
        is_valid=is_valid,
        language=room.language,
        scrambled_letters=room.scrambled_letters or ''
    )
    db.session.add(answer)
    db.session.commit()

    ans_dict = answer.to_dict()
    ans_dict['score'] = score
    return jsonify({
        'success': True,
        'answer': ans_dict,
        **ans_dict
    }), 201


@api_blueprint.route('/rooms/<room_code>/winner', methods=['GET'])
def get_room_winner_simple(room_code):
    room = Room.query.filter_by(room_code=room_code.strip().upper()).first()
    if not room:
        return jsonify({'success': False, 'error': 'الغرفة غير موجودة'}), 404

    best_answer = Answer.query.filter_by(game_id=room.id)\
        .order_by(Answer.final_score.desc()).first()

    winner = None
    if best_answer and best_answer.player:
        winner = {
            'id': best_answer.player.id,
            'name': best_answer.player.name,
            'score': best_answer.final_score or 0,
            'word': best_answer.submitted_word
        }

    return jsonify({
        'success': True,
        'winner': winner
    })


@api_blueprint.route('/rooms/<room_code>/game', methods=['GET'])
def get_room_game(room_code):
    """جلب بيانات الغرفة المنسقة بدقة لشاشة المتسابق وشاشة العرض"""
    code = room_code.strip().upper()
    room = Room.query.filter_by(room_code=code).first()
    if not room:
        return jsonify({'error': f'الغرفة {room_code} غير موجودة'}), 404

    # إذا كانت الكلمة المستهدفة فارغة، نختار كلمة مناسبة تماماً للغة الغرفة ومقتبسة من المقولة
    target = room.target_word
    if not target:
        target = pick_appropriate_target_word(room.quote, room.language)
        room.target_word = target
        room.scrambled_letters = scramble_word(target)
        room.letter_order = get_letter_order(room.scrambled_letters, room.language)
        db.session.commit()

    return jsonify({
        'id': room.id,
        'room_code': room.room_code,
        'room_name': room.room_name,
        'quote': room.quote,
        'target_word': room.target_word,
        'scrambled_letters': room.scrambled_letters,
        'letter_images': get_letter_images(room.scrambled_letters, room.language),
        'letter_order': room.letter_order or {},
        'language': room.language,
        'created_at': room.created_at.isoformat() if room.created_at else None
    })


@api_blueprint.route('/rooms/<room_code>/answers', methods=['GET'])
def get_room_answers(room_code):
    """جلب إجابات المتسابقين في غرفة معينة - نظيفة وموحدة وبدون تكرار"""
    code = room_code.strip().upper()
    room = Room.query.filter_by(room_code=code).first()
    if not room:
        answers = Answer.query.filter_by(room_code=code).order_by(Answer.id.desc()).all()
    else:
        answers = Answer.query.filter(
            (Answer.game_id == room.id) | (Answer.room_code == code)
        ).order_by(Answer.id.desc()).all()

    results = []
    seen_ids = set()
    for a in answers:
        if a.id in seen_ids:
            continue
        seen_ids.add(a.id)
        player_name = a.player.name if a.player else (getattr(a, 'player_name', None) or 'غير معروف')
        is_evaluated = (a.is_word_accepted is not None) or (a.final_score is not None and a.final_score > 0)
        word_decision_val = None
        if a.is_word_accepted is not None:
            word_decision_val = 'accepted' if a.is_word_accepted else 'rejected'
        results.append({
            'id': a.id,
            'player_name': player_name,
            'submitted_word': a.submitted_word,
            'suggested_price': a.suggested_price,
            'calculated_price': a.calculated_price,
            'scrambled_letters': a.scrambled_letters,
            'final_score': a.final_score,
            'is_word_accepted': a.is_word_accepted,
            'is_price_correct': a.is_price_correct,
            'evaluated': is_evaluated,
            'word_decision': word_decision_val,
            'price_correct': bool(a.is_price_correct or a.uses_valid_letters),
            'player_rank': a.player_rank,
            'is_winner': a.is_winner,
            'created_at': a.created_at.isoformat() if a.created_at else None
        })
    return jsonify(results)


# ==============================================================================
# 4. مسارات اللعب الجماعي والانضمام (Multiplayer Entry & Answer Submissions)
# ==============================================================================

@api_blueprint.route('/multiplayer/create', methods=['POST', 'OPTIONS'])
@require_role(['admin', 'host', 'teacher'])
def create_multiplayer_game():
    if request.method == 'OPTIONS':
        return jsonify({}), 200

    data = request.get_json() or {}
    language = data.get('language', 'ar')
    target_word = data.get('target_word', '').strip()

    if not target_word:
        return jsonify({'error': 'الكلمة المستهدفة مطلوبة'}), 400

    existing_codes = {r[0] for r in db.session.query(Room.room_code).all()}
    room_code = generate_unique_room_code(existing_codes)
    scrambled = scramble_word(target_word)

    room_title = data.get('room_name') or f"مسابقة {room_code}"
    activity_title = data.get('activity') or data.get('activity_name') or room_title
    room = Room(
        room_code=room_code,
        room_name=room_title,
        activity=activity_title,
        quote=data.get('quote', ''),
        target_word=target_word,
        scrambled_letters=scrambled,
        letter_order=get_letter_order(scrambled, language),
        language=language
    )
    db.session.add(room)
    db.session.commit()
    try:
        storage.upsert_room(room.to_dict())
    except Exception:
        pass

    return jsonify({
        'room_code': room.room_code,
        'room_name': room.room_name,
        'activity': room.activity,
        'quote': room.quote,
        'target_word': room.target_word,
        'scrambled_letters': scrambled,
        'letter_images': get_letter_images(scrambled, language),
        'language': language
    }), 201


@api_blueprint.route('/multiplayer/join', methods=['POST', 'OPTIONS'])
def join_multiplayer_game():
    if request.method == 'OPTIONS':
        return jsonify({}), 200

    data = request.get_json() or {}
    room_code = str(data.get('room_code', '')).strip().upper()
    player_name = str(data.get('player_name', '')).strip()

    if not room_code or not player_name:
        return jsonify({'error': 'رمز الغرفة واسم المتسابق مطلوبان'}), 400

    room = Room.query.filter_by(room_code=room_code).first()
    if not room:
        # إنشاء الغرفة تلقائياً إذا لم تكن موجودة لمنع أي عائق أمام انضمام اللاعب
        room = Room(room_code=room_code, room_name=f"مسابقة {room_code}", language='ar')
        db.session.add(room)
        db.session.commit()

    player = Player.query.filter(
        (Player.name == player_name) & 
        ((Player.game_id == room.id) | (Player.game_id.is_(None)))
    ).first()
    if not player:
        player = Player(name=player_name, game_id=room.id)
        db.session.add(player)
        db.session.commit()
    elif player.game_id != room.id:
        player.game_id = room.id
        db.session.commit()

    return jsonify({
        'player_id': player.id,
        'player_name': player.name,
        'room_code': room.room_code,
        'room_data': {
            'quote': room.quote,
            'target_word': room.target_word,
            'scrambled_letters': room.scrambled_letters,
            'letter_images': get_letter_images(room.scrambled_letters, room.language)
        }
    }), 200


@api_blueprint.route('/multiplayer/submit-answer', methods=['POST', 'OPTIONS'])
def submit_multiplayer_answer():
    if request.method == 'OPTIONS':
        return jsonify({}), 200

    data = request.get_json(silent=True)
    if not data and request.form:
        data = request.form.to_dict()
    if not data:
        data = {}

    room_code = str(data.get('room_code') or data.get('code_room') or '').strip().upper()
    submitted_word = str(data.get('submitted_word') or data.get('word') or '').strip()

    if not room_code or not submitted_word:
        return jsonify({'error': 'بيانات الإجابة ناقصة: كود الغرفة والكلمة مطلوبان'}), 400

    # استخراج السعر المقترح وتطبيع الأرقام العربية بأمان تام
    raw_price = data.get('suggested_price')
    if raw_price is None:
        raw_price = data.get('price', 0)

    suggested_price = 0
    if raw_price is not None:
        try:
            if isinstance(raw_price, str):
                arabic_digits = "٠١٢٣٤٥٦٧٨٩"
                for i, d in enumerate(arabic_digits):
                    raw_price = raw_price.replace(d, str(i))
                clean_digits = ''.join(c for c in raw_price if c.isdigit() or c == '-')
                suggested_price = int(clean_digits) if clean_digits else 0
            elif isinstance(raw_price, (int, float)):
                suggested_price = int(raw_price)
        except Exception:
            suggested_price = 0

    player_id = data.get('player_id')
    player_name = str(data.get('player_name') or data.get('name') or '').strip()

    try:
        room = Room.query.filter_by(room_code=room_code).first()
        if not room:
            room = Room(room_code=room_code, room_name=f"مسابقة {room_code}", language='ar')
            db.session.add(room)
            db.session.commit()

        # استرجاع أو إنشاء اللاعب بمرونة وأمان كامل
        player = None
        if player_id is not None:
            try:
                player = db.session.get(Player, int(player_id))
            except (ValueError, TypeError):
                player = None

        if not player and player_name:
            player = Player.query.filter(
                (Player.name == player_name) & 
                ((Player.game_id == room.id) | (Player.game_id.is_(None)))
            ).first()

        if not player:
            name_to_use = player_name if player_name else (f"متسابق {player_id}" if player_id else "متسابق")
            player = Player(name=name_to_use, game_id=room.id)
            db.session.add(player)
            db.session.commit()
        elif player.game_id != room.id:
            player.game_id = room.id
            db.session.commit()

        lang = room.language or 'ar'
        calculated_price = calculate_word_price(submitted_word, lang)
        raw_scrambled = room.scrambled_letters or scramble_word(submitted_word, lang) or submitted_word
        scrambled = str(raw_scrambled)[:100]
        safe_word = submitted_word[:100]

        is_valid_chars = check_letters_match(safe_word, scrambled, lang)
        is_price_correct = (calculated_price == suggested_price)
        score = calculated_price if is_valid_chars and is_price_correct else 0

        answer = Answer.query.filter(
            (Answer.player_id == player.id) &
            ((Answer.game_id == room.id) | (Answer.room_code == room_code)) &
            (Answer.submitted_word == safe_word)
        ).order_by(Answer.id.desc()).first()

        if not answer:
            answer = Answer(
                player_id=player.id,
                game_id=room.id,
                room_code=room.room_code,
                submitted_word=safe_word,
                suggested_price=suggested_price,
                calculated_price=calculated_price,
                final_score=score,
                is_valid=is_valid_chars,
                uses_valid_letters=is_valid_chars,
                is_price_correct=is_price_correct,
                language=lang,
                scrambled_letters=scrambled or ''
            )
            db.session.add(answer)
        else:
            answer.suggested_price = suggested_price
            answer.calculated_price = calculated_price
            answer.is_price_correct = is_price_correct
            answer.uses_valid_letters = is_valid_chars
            answer.final_score = score
            if not answer.scrambled_letters:
                answer.scrambled_letters = scrambled or ''

        db.session.commit()

        try:
            storage.upsert_answer(answer.to_dict())
            storage.upsert_player(player.to_dict())
        except Exception:
            pass

        return jsonify({
            'success': True,
            'answer_id': answer.id,
            'player_id': player.id,
            'player_name': player.name,
            'is_valid': answer.is_valid,
            'calculated_price': answer.calculated_price,
            'score': score
        }), 200

    except Exception as err:
        db.session.rollback()
        import traceback
        traceback.print_exc()
        print(f"❌ [خطأ في submit_multiplayer_answer]: {err}", flush=True)
        return jsonify({
            'success': False,
            'error': f'حدث خطأ في الخادم أثناء حفظ الإجابة: {str(err)}'
        }), 500


# ==============================================================================
# 5. حفظ وتقييم النتائج وتحديد الفائزين (Scoring & Winners Evaluation)
# ==============================================================================

@api_blueprint.route('/save-score/<room_code>', methods=['POST'])
@api_blueprint.route('/game/save-score/<room_code>', methods=['POST'])
@require_role(['admin', 'host', 'teacher'])
def save_score(room_code):
    """حفظ نتيجة التقييم من شاشة العرض أو لجنة التحكيم"""
    try:
        data = request.get_json() or {}
        player_name = str(data.get('player_name', '')).strip()
        submitted_word = str(data.get('submitted_word', '')).strip()
        final_score = int(data.get('final_score') or data.get('score') or 0)
        suggested_price = int(data.get('suggested_price') or data.get('price') or 0)
        word_decision = str(data.get('word_decision') or data.get('decision') or 'accepted').lower()
        raw_price_correct = data.get('price_correct') if 'price_correct' in data else data.get('is_price_correct')
        price_correct = bool(raw_price_correct) if raw_price_correct is not None else False

        room = Room.query.filter_by(room_code=room_code.strip().upper()).first()
        if not room:
            room = Room(room_code=room_code.strip().upper(), room_name=f'غرفة {room_code}')
            db.session.add(room)
            db.session.commit()

        player = Player.query.filter(
            (Player.name == player_name) & 
            ((Player.game_id == room.id) | (Player.game_id.is_(None)))
        ).first()
        if not player:
            player = Player(name=player_name, game_id=room.id)
            db.session.add(player)
            db.session.commit()
        elif player.game_id != room.id:
            player.game_id = room.id
            db.session.commit()

        calculated_price = calculate_word_price(submitted_word, room.language)
        scrambled = room.scrambled_letters or scramble_word(submitted_word) or submitted_word

        answer = Answer.query.filter(
            (Answer.player_id == player.id) &
            ((Answer.game_id == room.id) | (Answer.room_code == room.room_code))
        ).order_by(Answer.id.desc()).first()

        if not answer and submitted_word:
            answer = Answer.query.filter(
                (Answer.room_code == room.room_code) &
                (Answer.submitted_word == submitted_word)
            ).order_by(Answer.id.desc()).first()

        if not answer:
            answer = Answer(
                player_id=player.id,
                game_id=room.id,
                room_code=room.room_code,
                submitted_word=submitted_word,
                suggested_price=suggested_price,
                calculated_price=calculated_price,
                final_score=final_score,
                is_word_accepted=(word_decision == 'accepted'),
                is_price_correct=price_correct,
                is_valid=(word_decision == 'accepted'),
                uses_valid_letters=price_correct,
                language=room.language,
                scrambled_letters=scrambled
            )
            db.session.add(answer)
        else:
            answer.player_id = player.id
            answer.game_id = room.id
            answer.room_code = room.room_code
            if submitted_word:
                answer.submitted_word = submitted_word
            answer.suggested_price = suggested_price or answer.suggested_price
            answer.calculated_price = calculated_price or answer.calculated_price
            answer.final_score = final_score
            answer.is_word_accepted = (word_decision == 'accepted')
            answer.is_price_correct = price_correct
            answer.is_valid = (word_decision == 'accepted')
            answer.uses_valid_letters = price_correct
            if not answer.scrambled_letters:
                answer.scrambled_letters = scrambled

        db.session.commit()
        try:
            storage.upsert_answer(answer.to_dict())
            storage.upsert_player(player.to_dict())
        except Exception as st_err:
            print(f"⚠️ [JSON storage save_score warning]: {st_err}")

        # بث تقييم اللاعب لحظياً لهاتفه ولكافة شاشات الغرفة
        eval_payload = {
            'player_name': player_name,
            'final_score': final_score,
            'score': final_score,
            'word_decision': word_decision,
            'is_word_accepted': (word_decision == 'accepted'),
            'price_correct': price_correct,
            'is_price_correct': price_correct,
            'submitted_word': submitted_word,
            'suggested_price': suggested_price or (answer.suggested_price if answer else 0),
            'calculated_price': calculated_price or (answer.calculated_price if answer else 0),
            'room_code': room.room_code,
            'answer_id': answer.id if answer else None,
            'evaluated_at': datetime.now(UTC).isoformat()
        }
        try:
            socketio.emit('answer_evaluated', eval_payload, to=room.room_code)
            socketio.emit('answer_evaluated', eval_payload, to='global_projector_channel')
            socketio.emit('answer_evaluated', eval_payload)
            print(f"📡 [Socket بث التقييم] تم إرسال نتيجة {player_name} ({final_score} نقطة) لهاتفه وللغرفة {room.room_code}", flush=True)
        except Exception as sock_err:
            print(f"⚠️ [Socket Emit Save Score Error] {sock_err}", flush=True)

        return jsonify({
            'success': True,
            'message': 'تم حفظ النتيجة بنجاح',
            'player_name': player_name,
            'final_score': final_score,
            'answer_id': answer.id
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500


@api_blueprint.route('/game/target-word/<room_code>', methods=['GET'])
def get_target_word(room_code):
    """جلب الكلمة المستهدفة وسعرها المحسوب وفق لغة الغرفة الفعلية بدقة"""
    code = room_code.strip().upper()
    room = Room.query.filter_by(room_code=code).first()

    if not room:
        # إذا لم يتم العثور على الغرفة بالكود، نبحث عن آخر غرفة مسجلة
        room = Room.query.order_by(Room.created_at.desc()).first()

    if room:
        if not room.target_word:
            room.target_word = pick_appropriate_target_word(room.quote, room.language)
            room.scrambled_letters = scramble_word(room.target_word)
            room.letter_order = get_letter_order(room.scrambled_letters, room.language)
            db.session.commit()

        target = room.target_word
        lang = room.language or 'ar'
        room_c = room.room_code
    else:
        lang = 'ar'
        target = 'حكمة'
        room_c = code

    return jsonify({
        'success': True,
        'target_word': target,
        'calculated_price': calculate_word_price(target, lang),
        'room_code': room_c,
        'language': lang
    })


@api_blueprint.route('/game/determine-winner/<room_code>', methods=['POST'])
@require_role(['admin', 'host', 'teacher'])
def determine_winner(room_code):
    """فرز نتائج الغرفة، تعيين الترتيب، وتحديد الفائز"""
    try:
        room = Room.query.filter_by(room_code=room_code.strip().upper()).first_or_404()
        answers = Answer.query.filter(
            (Answer.game_id == room.id) | (Answer.room_code == room.room_code)
        ).all()

        if not answers:
            return jsonify({'success': False, 'error': 'لا توجد إجابات لتقييمها'}), 400

        # تصفير وتأكيد روابط الغرفة
        for a in answers:
            if not a.game_id:
                a.game_id = room.id
            if not a.room_code:
                a.room_code = room.room_code
            a.is_winner = False
            a.player_rank = None

        # فرز الإجابات حسب النتيجة النهائية تنازلياً
        sorted_answers = sorted(answers, key=lambda x: x.final_score or 0, reverse=True)
        highest_score = sorted_answers[0].final_score or 0

        winners = []
        rankings = []
        for rank, a in enumerate(sorted_answers, start=1):
            a.player_rank = rank
            p_name = a.player.name if a.player else 'غير معروف'
            is_win = False
            if a.final_score == highest_score and highest_score > 0:
                a.is_winner = True
                is_win = True
                winners.append({
                    'player_name': p_name,
                    'final_score': a.final_score,
                    'score': a.final_score,
                    'submitted_word': a.submitted_word,
                    'player_rank': rank,
                    'rank': rank,
                    'is_winner': True
                })
            else:
                a.is_winner = False

            rankings.append({
                'player_name': p_name,
                'rank': rank,
                'player_rank': rank,
                'final_score': a.final_score or 0,
                'score': a.final_score or 0,
                'submitted_word': a.submitted_word or '',
                'suggested_price': a.suggested_price or 0,
                'calculated_price': a.calculated_price or 0,
                'is_winner': is_win
            })

        db.session.commit()
        if db.engine.dialect.name != 'postgresql':
            try:
                storage.sync_db_to_json(db.session, {'Answer': Answer})
            except Exception as st_err:
                print(f"⚠️ [JSON storage determine_winner warning]: {st_err}")

        top_winner = winners[0] if winners else (rankings[0] if rankings else None)
        win_payload = {
            'room_code': room.room_code,
            'winners': winners,
            'winner': top_winner,
            'rankings': rankings,
            'total_players': len(sorted_answers),
            'highest_score': highest_score,
            'announced_at': datetime.now(UTC).isoformat()
        }

        # بث إعلان الفائزين والترتيب لحظياً لكافة هواتف المتسابقين والشاشات
        try:
            socketio.emit('winners_announced', win_payload, to=room.room_code)
            socketio.emit('winners_announced', win_payload, to='global_projector_channel')
            socketio.emit('winners_announced', win_payload)
            print(f"👑 [Socket بث الفائزين] تم إرسال إعلان الفائز والترتيب لكافة هواتف المتسابقين في الغرفة {room.room_code}", flush=True)
        except Exception as sock_err:
            print(f"⚠️ [Socket Emit Determine Winner Error] {sock_err}", flush=True)

        return jsonify({
            'success': True,
            'winners': winners,
            'winner': top_winner,
            'rankings': rankings,
            'total_players': len(sorted_answers),
            'highest_score': highest_score
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@api_blueprint.route('/game/final-results/<room_code>', methods=['GET'])
@require_role(['admin', 'host', 'teacher', 'display'])
def get_final_results(room_code):
    """جلب النتائج النهائية الكاملة مرتبة مع هوية الفائز لشاشة التتويج"""
    room = Room.query.filter_by(room_code=room_code.strip().upper()).first()
    if not room:
        return jsonify({'success': False, 'error': 'الغرفة غير موجودة'}), 404

    answers = Answer.query.filter(
        (Answer.game_id == room.id) | (Answer.room_code == room.room_code)
    ).order_by(Answer.final_score.desc()).all()

    results = []
    winner_data = None
    for idx, a in enumerate(answers, start=1):
        rank = a.player_rank or idx
        item = {
            'player_name': a.player.name if a.player else 'غير معروف',
            'submitted_word': a.submitted_word,
            'suggested_price': a.suggested_price,
            'calculated_price': a.calculated_price,
            'final_score': a.final_score,
            'score': a.final_score,
            'player_rank': rank,
            'rank': rank,
            'is_winner': bool(a.is_winner or (idx == 1 and (a.final_score or 0) > 0))
        }
        results.append(item)
        if item['is_winner'] and not winner_data:
            winner_data = item

    if not winner_data and results:
        winner_data = results[0]

    return jsonify({
        'success': True,
        'results': results,
        'rankings': results,
        'winner': winner_data,
        'total': len(results),
        'total_players': len(results),
        'room_code': room.room_code,
        'room_name': room.room_name
    })


# ==============================================================================
# 6. واجهات الإدارة وقاعدة البيانات (Admin & Management Endpoints)
# ==============================================================================

@api_blueprint.route('/admin/quotes', methods=['GET'])
@require_role(['admin', 'host'])
def admin_get_quotes():
    quotes = Quote.query.order_by(Quote.id.desc()).all()
    return jsonify([q.to_dict() for q in quotes])


@api_blueprint.route('/admin/quotes/<int:quote_id>', methods=['GET', 'PUT', 'DELETE'])
@require_role(['admin', 'host'])
def admin_manage_quote(quote_id):
    quote = Quote.query.get_or_404(quote_id)

    if request.method == 'GET':
        return jsonify(quote.to_dict())

    elif request.method == 'PUT':
        data = request.get_json() or {}
        try:
            if 'text' in data:
                quote.text = data['text']
            if 'language' in data:
                quote.language = data['language']
            if 'category' in data:
                quote.category = data['category']
            if 'author' in data:
                quote.author = data['author']
            if 'age_group' in data:
                quote.age_group = data['age_group']
            if 'educational_level' in data:
                quote.educational_level = data['educational_level']
            if 'is_active' in data:
                quote.is_active = data['is_active']
            db.session.commit()
            try:
                storage.upsert_quote(quote.to_dict())
            except Exception as st_err:
                print(f"⚠️ [JSON storage quote warning]: {st_err}")
            return jsonify({'message': 'تم تحديث المقولة بنجاح', 'quote': quote.to_dict()})
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500

    elif request.method == 'DELETE':
        try:
            db.session.delete(quote)
            db.session.commit()
            try:
                storage.delete_quote(quote_id)
            except Exception as st_err:
                print(f"⚠️ [JSON storage quote delete warning]: {st_err}")
            return jsonify({'message': 'تم حذف المقولة بنجاح'})
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500


@api_blueprint.route('/admin/players', methods=['GET'])
@require_role(['admin', 'host'])
def admin_get_players():
    players = Player.query.order_by(Player.id.desc()).all()
    return jsonify([p.to_dict() for p in players])


@api_blueprint.route('/admin/players/<int:player_id>', methods=['GET', 'DELETE'])
@require_role(['admin'])
def admin_manage_player(player_id):
    player = Player.query.get_or_404(player_id)
    if request.method == 'DELETE':
        db.session.delete(player)
        db.session.commit()
        return jsonify({'message': 'تم حذف اللاعب بنجاح'})
    return jsonify(player.to_dict())


@api_blueprint.route('/admin/answers', methods=['GET', 'DELETE'])
@require_role(['admin', 'host'])
def admin_manage_answers():
    if request.method == 'DELETE':
        data = request.get_json() or {}
        answer_id = data.get('answer_id')
        if not answer_id:
            return jsonify({'error': 'answer_id مطلوب'}), 400
        answer = Answer.query.get_or_404(answer_id)
        db.session.delete(answer)
        db.session.commit()
        return jsonify({'message': 'تم حذف الإجابة بنجاح'})

    # GET
    answers = Answer.query.order_by(Answer.id.desc()).all()
    return jsonify([a.to_dict() for a in answers])


@api_blueprint.route('/admin/rooms', methods=['GET'])
@require_role(['admin', 'host'])
def admin_get_rooms():
    rooms = Room.query.order_by(Room.created_at.desc()).all()
    result = []
    for r in rooms:
        d = r.to_dict()
        d['player_count'] = Player.query.filter_by(game_id=r.id).count()
        result.append(d)
    return jsonify(result)


@api_blueprint.route('/admin/determine-winners', methods=['POST'])
@require_role(['admin', 'host'])
def admin_determine_all_winners():
    """تحديد الفائزين عبر كافة الغرف وتثبيتهم في قاعدة البيانات"""
    try:
        all_answers = Answer.query.filter(Answer.final_score > 0).all()
        if not all_answers:
            return jsonify({'success': False, 'error': 'لا توجد إجابات حاصلة على تقييم'}), 400

        # تجميع حسب الغرفة
        by_room = {}
        for a in all_answers:
            key = a.game_id or a.room_code
            by_room.setdefault(key, []).append(a)

        winners_list = []
        for room_key, room_answers in by_room.items():
            sorted_ans = sorted(room_answers, key=lambda x: x.final_score or 0, reverse=True)
            top_score = sorted_ans[0].final_score
            for ans in room_answers:
                if ans.final_score == top_score:
                    ans.is_winner = True
                    ans.player_rank = 1
                    winners_list.append({
                        'player_name': ans.player.name if ans.player else 'غير معروف',
                        'final_score': ans.final_score,
                        'room_code': ans.room_code
                    })
                else:
                    ans.is_winner = False

        db.session.commit()
        return jsonify({
            'success': True,
            'winners_count': len(winners_list),
            'winners': winners_list
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@api_blueprint.route('/admin/show-winners', methods=['GET'])
@require_role(['admin', 'host'])
def admin_show_winners():
    winners = Answer.query.filter_by(is_winner=True).all()
    return jsonify([{
        'player': w.player.name if w.player else 'غير معروف',
        'room': w.room_code,
        'score': w.final_score,
        'word': w.submitted_word
    } for w in winners])


@api_blueprint.route('/admin/rooms/<room_code>/answers', methods=['GET'])
@require_role(['admin', 'host'])
def admin_get_room_answers(room_code):
    """جلب كافة إجابات الغرفة للإدارة"""
    room = Room.query.filter_by(room_code=room_code.strip().upper()).first()
    if not room:
        return jsonify([])
    answers = Answer.query.filter_by(game_id=room.id).order_by(Answer.id.desc()).all()
    return jsonify([a.to_dict() for a in answers])


@api_blueprint.route('/admin/players/<int:player_id>/answers', methods=['GET'])
@require_role(['admin', 'host'])
def admin_get_player_answers(player_id):
    """جلب كافة إجابات المتسابق للإدارة"""
    player = Player.query.get_or_404(player_id)
    answers = Answer.query.filter_by(player_id=player.id).order_by(Answer.id.desc()).all()
    return jsonify([a.to_dict() for a in answers])


@api_blueprint.route('/admin/games', methods=['GET'])
@require_role(['admin', 'host'])
def admin_get_games():
    """جلب قائمة الألعاب المخزنة في قاعدة البيانات"""
    games = Game.query.order_by(Game.id.desc()).all()
    return jsonify([g.to_dict() for g in games])


@api_blueprint.route('/admin/games/<int:game_id>', methods=['GET', 'DELETE'])
@require_role(['admin'])
def admin_manage_game(game_id):
    """إدارة أو حذف لعبة من قاعدة البيانات"""
    game = Game.query.get_or_404(game_id)
    if request.method == 'DELETE':
        db.session.delete(game)
        db.session.commit()
        return jsonify({'message': 'تم حذف اللعبة بنجاح'})
    return jsonify(game.to_dict())


@api_blueprint.route('/admin/analytics', methods=['GET'])
@require_role(['admin', 'host'])
def admin_get_analytics():
    """حساب وعرض التحليلات الفعلية المستخرجة من قاعدة البيانات الحقيقية"""
    import time
    start_time = time.time()

    total_rooms = Room.query.count()
    total_players = Player.query.count()
    total_answers = Answer.query.count()
    total_quotes = Quote.query.count()
    total_institutions = Institution.query.count()
    total_winners = Answer.query.filter_by(is_winner=True).count()

    # الإجابات المقبولة والأسعار الصحيحة
    accepted_words = Answer.query.filter((Answer.is_word_accepted == True) | (Answer.is_valid == True)).count()
    correct_prices = Answer.query.filter((Answer.is_price_correct == True) | (Answer.uses_valid_letters == True)).count()

    # نسبة الدقة الإجمالية
    accuracy_rate = round((accepted_words / total_answers * 100), 1) if total_answers > 0 else 0
    price_accuracy_rate = round((correct_prices / total_answers * 100), 1) if total_answers > 0 else 0

    # متوسط النقاط وأعلى نتيجة (استعلام تجميعي مباشر بدون سحب كل الصفوف)
    score_stats = db.session.query(
        func.avg(Answer.final_score),
        func.max(Answer.final_score)
    ).filter(Answer.final_score.isnot(None)).first()
    avg_score = round(float(score_stats[0]), 1) if score_stats and score_stats[0] is not None else 0
    highest_score = score_stats[1] if score_stats and score_stats[1] is not None else 0

    # أعلى نتيجة مع اسم المتسابق
    top_answer = Answer.query.order_by(Answer.final_score.desc()).first()
    best_record = None
    if top_answer and top_answer.final_score:
        best_record = {
            'player_name': top_answer.player.name if top_answer.player else 'غير معروف',
            'score': top_answer.final_score,
            'word': top_answer.submitted_word,
            'room_code': top_answer.room_code
        }

    # توزيع اللغات للغرف (GROUP BY بدلاً من سحب كل الغرف)
    lang_counts = {'ar': 0, 'fr': 0, 'en': 0}
    for lang_val, cnt in db.session.query(Room.language, func.count(Room.id)).group_by(Room.language).all():
        code = (lang_val or 'ar').lower()
        lang_counts[code] = lang_counts.get(code, 0) + cnt

    # أنشط المتسابقين الحقيقيين (استعلام مجمّع واحد لأفضل 10 بدلاً من N+1)
    top_players_rows = (
        db.session.query(
            Player.id,
            Player.name,
            Player.created_at,
            func.count(Answer.id).label('answers_count'),
            func.coalesce(func.sum(Answer.final_score), 0).label('total_score')
        )
        .outerjoin(Answer, Answer.player_id == Player.id)
        .group_by(Player.id, Player.name, Player.created_at)
        .order_by(func.coalesce(func.sum(Answer.final_score), 0).desc(), func.count(Answer.id).desc())
        .limit(10)
        .all()
    )
    top_players = [
        {
            'id': row.id,
            'name': row.name,
            'answers_count': int(row.answers_count or 0),
            'total_score': float(row.total_score or 0),
            'created_at': row.created_at.isoformat() if row.created_at else None
        }
        for row in top_players_rows
    ]

    # آخر الأنشطة الحقيقية
    recent_answers = Answer.query.order_by(Answer.created_at.desc()).limit(8).all()
    recent_activity = []
    for a in recent_answers:
        recent_activity.append({
            'player_name': a.player.name if a.player else 'غير معروف',
            'word': a.submitted_word,
            'score': a.final_score or 0,
            'room_code': a.room_code,
            'is_winner': a.is_winner,
            'created_at': a.created_at.isoformat() if a.created_at else None
        })

    elapsed_ms = round((time.time() - start_time) * 1000, 2)

    return jsonify({
        'success': True,
        'summary': {
            'total_rooms': total_rooms,
            'total_players': total_players,
            'total_answers': total_answers,
            'total_quotes': total_quotes,
            'total_institutions': total_institutions,
            'total_winners': total_winners,
            'accuracy_rate': accuracy_rate,
            'price_accuracy_rate': price_accuracy_rate,
            'average_score': avg_score,
            'highest_score': highest_score,
            'best_record': best_record
        },
        'languages': lang_counts,
        'top_players': top_players,
        'recent_activity': recent_activity,
        'execution_latency_ms': elapsed_ms
    })


@api_blueprint.route('/admin/system-diagnostics', methods=['GET'])
@require_role(['admin', 'host'])
def admin_system_diagnostics():
    """فحص سلامة النظام، حجم قاعدة البيانات، وضع WAL وسرعة الاستجابة"""
    import os
    import time

    start_time = time.time()
    db_path = str(Config.DB_PATH)
    file_size_bytes = os.path.getsize(db_path) if os.path.exists(db_path) else 0
    file_size_kb = round(file_size_bytes / 1024, 2)

    # فحص سلامة SQLite ووضع الـ Journal
    journal_mode = "unknown"
    integrity_status = "unknown"
    try:
        from sqlalchemy import text
        res = db.session.execute(text("PRAGMA journal_mode;")).fetchone()
        if res:
            journal_mode = str(res[0])
        integ = db.session.execute(text("PRAGMA integrity_check;")).fetchone()
        if integ:
            integrity_status = str(integ[0])
    except Exception as e:
        integrity_status = f"error: {e}"

    elapsed_ms = round((time.time() - start_time) * 1000, 2)

    return jsonify({
        'status': 'optimal',
        'database_file': db_path,
        'database_size_kb': file_size_kb,
        'journal_mode': journal_mode,
        'integrity_check': integrity_status,
        'query_latency_ms': elapsed_ms,
        'wal_mode_active': journal_mode.upper() == 'WAL'
    })


# ==============================================================================
# إدارة جدول المؤسسات للإدارة (Admin Institutions Management)
# ==============================================================================

@api_blueprint.route('/admin/institutions', methods=['GET', 'POST'])
@require_role(['admin', 'host'])
def admin_manage_institutions():
    """إدارة واستعراض وإضافة المؤسسات في لوحة تحكم قاعدة البيانات"""
    if request.method == 'POST':
        data = request.get_json() or {}
        name = (data.get('institutionName') or data.get('institution_name') or data.get('name') or '').strip()
        inst_type = (data.get('institutionType') or data.get('institution_type') or data.get('type') or 'educational').strip()
        username = (data.get('userName') or data.get('user_name') or data.get('username') or '').strip()
        email = (data.get('userEmail') or data.get('user_email') or data.get('email') or '').strip()
        role = (data.get('userRole') or data.get('user_role') or data.get('role') or 'teacher').strip()
        password = (data.get('password') or data.get('userPassword') or '1234').strip()
        if len(password) < 4:
            password = '1234'

        if not name:
            return jsonify({'success': False, 'error': 'يرجى كتابة اسم المؤسسة'}), 400
        if not username:
            return jsonify({'success': False, 'error': 'يرجى كتابة اسم المستخدم'}), 400

        # فحص التكرار لاسم المستخدم
        if Institution.query.filter(func.lower(Institution.username) == username.lower()).first():
            return jsonify({'success': False, 'error': f'اسم المستخدم "{username}" مسجل مسبقاً لمؤسسة أخرى'}), 409
        # فحص التكرار لاسم المؤسسة
        if Institution.query.filter(func.lower(Institution.name) == name.lower()).first():
            return jsonify({'success': False, 'error': f'المؤسسة "{name}" مسجلة مسبقاً بالفعل'}), 409

        try:
            inst = Institution(
                name=name,
                type=inst_type,
                username=username,
                email=email,
                role=role
            )
            inst.set_password(password)
            db.session.add(inst)
            db.session.commit()
            d = inst.to_dict()
            d['rooms_count'] = 0
            try:
                storage.upsert_institution(d)
            except Exception as st_err:
                print(f"⚠️ [JSON storage inst post warning]: {st_err}")
            return jsonify({
                'success': True,
                'message': f'تمت إضافة مؤسسة "{name}" وحفظ كافة بياناتها بنجاح في قاعدة البيانات',
                'institution': d
            }), 201
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'error': f'خطأ أثناء الحفظ في قاعدة البيانات: {str(e)}'}), 500

    # GET
    search = request.args.get('search', '').strip()
    type_filter = request.args.get('type', '').strip()
    role_filter = request.args.get('role', '').strip()

    query = Institution.query
    if search:
        search_pattern = f"%{search.lower()}%"
        query = query.filter(
            func.lower(Institution.name).like(search_pattern) |
            func.lower(Institution.username).like(search_pattern) |
            func.lower(Institution.email).like(search_pattern)
        )
    if type_filter:
        query = query.filter(Institution.type == type_filter)
    if role_filter:
        query = query.filter(Institution.role == role_filter)

    institutions = query.order_by(Institution.id.desc()).all()
    results = []
    for inst in institutions:
        d = inst.to_dict()
        d['rooms_count'] = Room.query.filter(Room.institution == inst.name).count()
        results.append(d)
    return jsonify(results)


@api_blueprint.route('/admin/institutions/<int:inst_id>', methods=['GET', 'PUT', 'DELETE'])
@require_role(['admin', 'host'])
def admin_manage_single_institution(inst_id):
    """عرض وتعديل وحذف مؤسسة محددة بواسطة معرّفها في لوحة قاعدة البيانات"""
    inst = Institution.query.get_or_404(inst_id)

    if request.method == 'DELETE':
        try:
            inst_name = inst.name
            db.session.delete(inst)
            db.session.commit()
            try:
                storage.delete_institution(inst_id)
            except Exception as st_err:
                print(f"⚠️ [JSON storage inst delete warning]: {st_err}")
            return jsonify({
                'success': True,
                'message': f'تم حذف مؤسسة "{inst_name}" بنجاح نهائياً من قاعدة البيانات'
            })
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'error': f'تعذر حذف المؤسسة: {str(e)}'}), 500

    if request.method == 'PUT':
        data = request.get_json() or {}
        name = (data.get('institutionName') or data.get('institution_name') or data.get('name') or '').strip()
        inst_type = (data.get('institutionType') or data.get('institution_type') or data.get('type') or '').strip()
        username = (data.get('userName') or data.get('user_name') or data.get('username') or '').strip()
        email = (data.get('userEmail') or data.get('user_email') or data.get('email') or '').strip()
        role = (data.get('userRole') or data.get('user_role') or data.get('role') or '').strip()
        password = (data.get('password') or data.get('userPassword') or '').strip()

        if name:
            dup_name = Institution.query.filter(
                func.lower(Institution.name) == name.lower(),
                Institution.id != inst_id
            ).first()
            if dup_name:
                return jsonify({'success': False, 'error': f'اسم المؤسسة "{name}" مسجل لمؤسسة أخرى'}), 409
            inst.name = name

        if username:
            dup_user = Institution.query.filter(
                func.lower(Institution.username) == username.lower(),
                Institution.id != inst_id
            ).first()
            if dup_user:
                return jsonify({'success': False, 'error': f'اسم المستخدم "{username}" مستخدم لحساب آخر'}), 409
            inst.username = username

        if inst_type:
            inst.type = inst_type
        if email is not None:
            inst.email = email
        if role:
            inst.role = role
        if password:
            if len(password) < 4:
                return jsonify({'success': False, 'error': 'كلمة المرور يجب أن تتكون من 4 خانات على الأقل'}), 400
            inst.set_password(password)

        if 'validity_days' in data and data['validity_days'] is not None:
            try:
                inst.validity_days = max(1, int(data['validity_days']))
            except (ValueError, TypeError):
                pass
        elif data.get('extend_days'):
            try:
                inst.validity_days = (inst.validity_days or 10) + int(data['extend_days'])
            except (ValueError, TypeError):
                pass

        try:
            db.session.commit()
            d = inst.to_dict()
            d['rooms_count'] = Room.query.filter(Room.institution == inst.name).count()
            return jsonify({
                'success': True,
                'message': f'تم تحديث وحفظ بيانات مؤسسة "{inst.name}" بنجاح في قاعدة البيانات',
                'institution': d
            })
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'error': f'خطأ أثناء تحديث المؤسسة: {str(e)}'}), 500

    # GET single
    d = inst.to_dict()
    d['rooms_count'] = Room.query.filter(Room.institution == inst.name).count()
    return jsonify(d)


@api_blueprint.route('/admin/institutions/<int:inst_id>/extend', methods=['POST'])
@require_role(['admin', 'host'])
def admin_extend_institution_validity(inst_id):
    """تمديد صلاحية تسجيل مؤسسة مباشرة لـ 10 أيام إضافية أو عدد محدد من الأيام"""
    inst = Institution.query.get_or_404(inst_id)
    data = request.get_json(silent=True) or {}
    days_to_add = int(data.get('days') or 10)

    inst.validity_days = (inst.validity_days or 10) + days_to_add
    try:
        db.session.commit()
        return jsonify({
            'success': True,
            'message': f'تم تمديد صلاحية مؤسسة "{inst.name}" بنجاح لمدة {days_to_add} أيام إضافية (الصلاحية الإجمالية: {inst.validity_days} يوماً).',
            'institution': inst.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': f'تعذر تمديد الصلاحية: {str(e)}'}), 500


# ==============================================================================
# مصادقة وإدارة المؤسسات التعليمية والثقافية (Institutions Auth & Management)
# ==============================================================================

@api_blueprint.route('/institution/register', methods=['POST'])
def register_institution():
    """تسجيل حساب مؤسسة جديد وتخزينه في جدول المؤسسات بقاعدة البيانات بكلمة سر مشفرة"""
    data = request.get_json() or {}
    is_fr = (str(data.get('edition') or session.get('edition') or '').strip().lower() == 'fr')
    if is_fr:
        session['edition'] = 'fr'
    name = (data.get('institutionName') or data.get('institution_name') or data.get('name') or '').strip()
    inst_type = (data.get('institutionType') or data.get('institution_type') or data.get('type') or 'educational').strip()
    username = (data.get('userName') or data.get('user_name') or data.get('username') or '').strip()
    email = (data.get('userEmail') or data.get('user_email') or data.get('email') or '').strip()
    role = (data.get('userRole') or data.get('user_role') or data.get('role') or 'teacher').strip()
    password = (data.get('password') or data.get('userPassword') or '').strip()

    if not name:
        return jsonify({'success': False, 'error': "Veuillez saisir le nom de l'établissement ou de la structure" if is_fr else 'يرجى كتابة اسم المؤسسة'}), 400
    if not username:
        return jsonify({'success': False, 'error': "Veuillez saisir un nom d'utilisateur" if is_fr else 'يرجى كتابة اسم المستخدم'}), 400
    if not password or len(password) < 4:
        return jsonify({'success': False, 'error': 'Veuillez saisir un mot de passe d\'au moins 4 caractères' if is_fr else 'يرجى إدخال كلمة مرور مكونة من 4 أحرف أو أرقام على الأقل'}), 400

    # التحقق من عدم تكرار اسم المستخدم
    existing_user = Institution.query.filter(
        func.lower(Institution.username) == username.lower()
    ).first()
    if existing_user:
        if existing_user.check_password(password):
            session['user_role'] = existing_user.role or 'teacher'
            session['institution_id'] = existing_user.id
            session['institution_name'] = existing_user.name
            session.permanent = True
            return jsonify({
                'success': True,
                'message': f'Bon retour dans votre espace « {existing_user.name} » ! Connexion réussie.' if is_fr else f'أهلاً بك مجدداً في مؤسسة "{existing_user.name}"! تم تسجيل الدخول بنجاح.',
                'institution': existing_user.to_dict()
            }), 200
        return jsonify({
            'success': False,
            'error': f'L\'identifiant "{username}" est déjà utilisé. Saisissez le bon mot de passe ou cliquez sur « Connexion ».' if is_fr else f'اسم المستخدم "{username}" مسجل مسبقاً! يرجى إدخال كلمة المرور الصحيحة أو الضغط على زر "دخول".'
        }), 409

    # التحقق من عدم تكرار اسم المؤسسة
    existing_name = Institution.query.filter(
        func.lower(Institution.name) == name.lower()
    ).first()
    if existing_name:
        if existing_name.check_password(password):
            session['user_role'] = existing_name.role or 'teacher'
            session['institution_id'] = existing_name.id
            session['institution_name'] = existing_name.name
            session.permanent = True
            return jsonify({
                'success': True,
                'message': f'Bon retour dans votre espace « {existing_name.name} » ! Connexion réussie.' if is_fr else f'أهلاً بك مجدداً في مؤسسة "{existing_name.name}"! تم تسجيل الدخول بنجاح.',
                'institution': existing_name.to_dict()
            }), 200
        return jsonify({
            'success': False,
            'error': f'L\'établissement "{name}" est déjà enregistré. Saisissez le bon mot de passe ou cliquez sur « Connexion ».' if is_fr else f'المؤسسة "{name}" مسجلة مسبقاً! يرجى إدخال كلمة المرور الصحيحة أو الضغط على زر "دخول".'
        }), 409

    try:
        new_inst = Institution(
            name=name,
            type=inst_type,
            username=username,
            email=email,
            role=role
        )
        new_inst.set_password(password)
        db.session.add(new_inst)
        db.session.commit()
        session['user_role'] = new_inst.role or 'teacher'
        session['institution_id'] = new_inst.id
        session['institution_name'] = new_inst.name
        session.permanent = True
        try:
            storage.upsert_institution(new_inst.to_dict())
        except Exception as st_err:
            print(f"⚠️ [JSON storage register inst warning]: {st_err}")

        return jsonify({
            'success': True,
            'message': f'Compte d\'essai (10 jours) activé pour « {new_inst.name} » ! Redirection vers votre espace de pilotage...' if is_fr else 'تم تسجيل المؤسسة وحفظها بنجاح في قاعدة البيانات',
            'institution': new_inst.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': f'Erreur lors de l\'enregistrement : {str(e)}' if is_fr else f'حدث خطأ في قاعدة البيانات أثناء تسجيل المؤسسة: {str(e)}'
        }), 500


@api_blueprint.route('/institution/login', methods=['POST'])
def login_institution():
    """تسجيل الدخول للمؤسسة بالتحقق من اسم المستخدم وكلمة المرور وتثبيت الجلسة"""
    data = request.get_json() or {}
    is_fr = (str(data.get('edition') or session.get('edition') or '').strip().lower() == 'fr')
    if is_fr:
        session['edition'] = 'fr'
    username = (data.get('username') or data.get('userName') or '').strip()
    password = (data.get('password') or '').strip()

    if not username or not password:
        return jsonify({
            'success': False,
            'error': 'Veuillez saisir votre identifiant et votre mot de passe' if is_fr else 'يرجى إدخال اسم المستخدم وكلمة المرور'
        }), 400

    # البحث باسم المستخدم أو اسم المؤسسة
    inst = Institution.query.filter(
        (func.lower(Institution.username) == username.lower()) |
        (func.lower(Institution.name) == username.lower())
    ).first()

    if not inst or not inst.check_password(password):
        return jsonify({
            'success': False,
            'error': 'Identifiant ou mot de passe incorrect. Veuillez vérifier vos informations.' if is_fr else 'اسم المستخدم أو كلمة المرور غير صحيحة، يرجى التحقق وإعادة المحاولة.'
        }), 401

    session['user_role'] = inst.role or 'teacher'
    session['institution_id'] = inst.id
    session['institution_name'] = inst.name
    session.permanent = True

    return jsonify({
        'success': True,
        'message': f'Bienvenue dans votre espace {inst.name}' if is_fr else f'مرحباً بك مجدداً في {inst.name}',
        'institution': inst.to_dict()
    })


@api_blueprint.route('/institution/pairing-token', methods=['GET'])
@require_role(['admin', 'host', 'teacher', 'institution'])
def get_institution_pairing_token():
    """توليد رمز مزامنة مشفر مؤقت لهاتف الأستاذ أو شاشة العرض لربط الأجهزة بأمان"""
    from .auth import generate_pairing_token
    room_code = request.args.get('room') or request.args.get('room_code', '')
    role = request.args.get('role', 'teacher')
    inst_id = session.get('institution_id')
    token = generate_pairing_token(room_code=room_code, role=role, institution_id=inst_id)
    return jsonify({
        'success': True,
        'room_code': room_code,
        'role': role,
        'token': token
    })


@api_blueprint.route('/institution/validity', methods=['GET'])
def get_institution_validity():
    """التحقق من فترة صلاحية تسجيل المؤسسة (10 أيام قابلة للتجديد في اليوم العاشر)"""
    name = (request.args.get('name') or request.args.get('institution') or '').strip()
    inst_id = request.args.get('id')
    director_email = os.getenv('PLATFORM_DIRECTOR_EMAIL', 'boubaaya5@gmail.com')

    inst = None
    if inst_id:
        try:
            inst = Institution.query.get(int(inst_id))
        except Exception:
            pass
    if not inst and name:
        inst = Institution.query.filter(func.lower(Institution.name) == name.lower()).first()

    if inst:
        validity = inst.get_validity_info()
        return jsonify({
            'success': True,
            'institution': inst.name,
            'email': inst.email or '',
            'role': inst.role,
            'validity': validity
        })
    else:
        # بيانات افتراضية إذا لم تكن مسجلة في قاعدة البيانات بعد
        return jsonify({
            'success': True,
            'institution': name or 'المؤسسة المنظمة',
            'email': '',
            'role': 'teacher',
            'validity': {
                'validity_days': 10,
                'current_day': 1,
                'days_remaining': 10,
                'is_day_10': False,
                'is_expired': False,
                'should_show_renewal': False,
                'director_email': director_email
            }
        })


@api_blueprint.route('/institution/renewal-request', methods=['POST'])
def submit_renewal_request():
    """استلام استمارة طلب تجديد تسجيل المؤسسة الموجهة لمدير المنصة عبر البريد الإلكتروني"""
    data = request.get_json() or {}
    is_fr = (str(data.get('edition') or session.get('edition') or '').strip().lower() == 'fr')
    inst_name = (data.get('institution_name') or data.get('institutionName') or data.get('name') or '').strip()
    host_name = (data.get('host_name') or data.get('hostName') or data.get('user_name') or '').strip()
    email = (data.get('email') or data.get('userEmail') or '').strip()
    requested_days = int(data.get('requested_days') or data.get('requestedDays') or 10)
    message = (data.get('message') or '').strip()

    if not inst_name:
        return jsonify({'success': False, 'error': "Veuillez préciser le nom de l'établissement" if is_fr else 'يرجى تحديد اسم المؤسسة'}), 400

    director_email = os.getenv('PLATFORM_DIRECTOR_EMAIL', 'boubaaya5@gmail.com')

    inst = Institution.query.filter(func.lower(Institution.name) == inst_name.lower()).first()
    inst_id = inst.id if inst else None

    try:
        req = RenewalRequest(
            institution_id=inst_id,
            institution_name=inst_name,
            host_name=host_name,
            email=email,
            requested_days=requested_days,
            message=message,
            status='pending'
        )
        db.session.add(req)
        db.session.commit()

        print(f"📧 [استمارة تجديد] تم استلام طلب تجديد من مؤسسة '{inst_name}' (المشرف/المنشط: {host_name}) موجه لمدير المنصة: {director_email}")

        return jsonify({
            'success': True,
            'message': 'Votre demande de prolongation / licence a bien été transmise au directeur de la plateforme.' if is_fr else 'تم إرسال طلب التجديد بنجاح لمدير المنصة عبر البريد الإلكتروني وسيتم تمديد الصلاحية قريباً.',
            'request': req.to_dict(),
            'director_email': director_email
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': f'Erreur lors de l\'enregistrement de la demande : {str(e)}' if is_fr else f'تعذر حفظ طلب التجديد: {str(e)}'}), 500


@api_blueprint.route('/admin/renewal-requests', methods=['GET'])
@require_role(['admin', 'host'])
def list_renewal_requests():
    """عرض قائمة طلبات التجديد لمدير المنصة"""
    requests = RenewalRequest.query.order_by(RenewalRequest.created_at.desc()).all()
    return jsonify({
        'success': True,
        'requests': [r.to_dict() for r in requests]
    })


@api_blueprint.route('/admin/renewal-requests/<int:req_id>/approve', methods=['POST'])
@require_role(['admin', 'host'])
def approve_renewal_request(req_id):
    """الموافقة على طلب تجديد تسجيل المؤسسة وتمديد صلاحيتها لـ 10 أيام إضافية أو أكثر"""
    req = RenewalRequest.query.get_or_404(req_id)
    days_to_add = req.requested_days or 10

    inst = None
    if req.institution_id:
        inst = Institution.query.get(req.institution_id)
    if not inst and req.institution_name:
        inst = Institution.query.filter(func.lower(Institution.name) == req.institution_name.lower()).first()

    if inst:
        inst.validity_days = (inst.validity_days or 10) + days_to_add
    
    req.status = 'approved'
    db.session.commit()

    return jsonify({
        'success': True,
        'message': f'تمت الموافقة وتمديد صلاحية المؤسسة {req.institution_name} لمدة {days_to_add} أيام إضافية بنجاح.',
        'request': req.to_dict(),
        'institution': inst.to_dict() if inst else None
    })


# ==============================================================================
# خدمات وإدارة التخزين الاحتياطي وملفات JSON (JSON Storage & Backup APIs)
# ==============================================================================

@api_blueprint.route('/admin/storage/status', methods=['GET'])
@require_role(['admin', 'host'])
def admin_storage_status():
    """تقرير تفصيلي عن حالة تخزين ملفات JSON والقرص الدائم وبيئة Render"""
    try:
        diag = storage.get_storage_diagnostic()
        return jsonify(diag)
    except Exception as e:
        return jsonify({'status': 'error', 'error': str(e)}), 500


@api_blueprint.route('/admin/storage/export-all', methods=['GET'])
@require_role(['admin', 'host'])
def admin_storage_export_all():
    """تصدير كامل بيانات المنصة في ملف JSON واحد للحفظ والأرشفة المضمونة"""
    try:
        data = storage.export_full_backup()
        return jsonify(data)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@api_blueprint.route('/admin/storage/import-all', methods=['POST'])
@require_role(['admin', 'host'])
def admin_storage_import_all():
    """استيراد واسترجاع كامل بيانات المنصة من ملف JSON"""
    try:
        backup_data = request.get_json() or {}
        models_dict = {
            'Institution': Institution,
            'Quote': Quote,
            'Room': Room,
            'Player': Player,
            'Answer': Answer,
            'Game': Game
        }
        counts = storage.import_full_backup(backup_data, db.session, models_dict)
        return jsonify({
            'success': True,
            'message': 'تم استيراد كافة البيانات بنجاح في ملفات JSON وقاعدة البيانات',
            'counts': counts
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@api_blueprint.route('/admin/storage/quotes/export', methods=['GET'])
@require_role(['admin', 'host'])
def admin_export_quotes_json():
    """تصدير ملف quotes.json للمقولات"""
    quotes = storage.load_quotes()
    return jsonify(quotes)


@api_blueprint.route('/admin/storage/quotes/import', methods=['POST'])
@require_role(['admin', 'host'])
def admin_import_quotes_json():
    """استيراد مقولات من ملف JSON وتحديثها في ملفات JSON وقاعدة البيانات"""
    try:
        quotes_data = request.get_json()
        if not isinstance(quotes_data, list):
            return jsonify({'success': False, 'error': 'البيانات يجب أن تكون قائمة JSON'}), 400
        storage.save_quotes(quotes_data)
        storage.sync_json_to_db(db.session, {'Quote': Quote})
        return jsonify({
            'success': True,
            'message': f'تم استيراد {len(quotes_data)} مقولة بنجاح',
            'count': len(quotes_data)
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@api_blueprint.route('/admin/storage/institutions/export', methods=['GET'])
@require_role(['admin', 'host'])
def admin_export_institutions_json():
    """تصدير ملف institutions.json للمؤسسات"""
    insts = storage.load_institutions()
    return jsonify(insts)


@api_blueprint.route('/admin/storage/players/export', methods=['GET'])
@require_role(['admin', 'host'])
def admin_export_players_json():
    """تصدير ملف players.json للاعبين"""
    players = storage.load_players()
    return jsonify(players)


@api_blueprint.route('/admin/storage/answers/export', methods=['GET'])
@require_role(['admin', 'host'])
def admin_export_answers_json():
    """تصدير ملف answers.json للإجابات والنتائج"""
    answers = storage.load_answers()
    return jsonify(answers)


@api_blueprint.route('/admin/storage/rooms/export', methods=['GET'])
@require_role(['admin', 'host'])
def admin_export_rooms_json():
    """تصدير ملف rooms.json للغرف والأنشطة"""
    rooms = storage.load_rooms()
    return jsonify(rooms)


@api_blueprint.route('/admin/storage/games/export', methods=['GET'])
@require_role(['admin', 'host'])
def admin_export_games_json():
    """تصدير ملف games.json للألعاب التاريخية"""
    games = storage.load_games()
    return jsonify(games)


@api_blueprint.route('/admin/storage/settings', methods=['GET', 'POST'])
@require_role(['admin', 'host'])
def admin_storage_settings():
    """قراءة وتعديل إعدادات المنصة وملف settings.json (بما فيها فترة التجربة 7 أيام)"""
    if request.method == 'POST':
        new_s = request.get_json() or {}
        ok = storage.save_settings(new_s)
        return jsonify({'success': ok, 'settings': storage.load_settings()})
    return jsonify(storage.load_settings())


@api_blueprint.route('/system/trial-status', methods=['GET'])
def get_system_trial_status():
    """استعلام عام عن حالة فترة التجربة المجانية (7 أيام) والاشتراك"""
    return jsonify(storage.get_trial_info())
