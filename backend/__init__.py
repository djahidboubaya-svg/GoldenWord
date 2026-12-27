import os
import sys
import shutil
from pathlib import Path
from datetime import datetime

# ضبط ترميز الإخراج على أنظمة Windows لتفادي أخطاء charmap عند طباعة الرموز التعبيرية
if sys.stdout and hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
if sys.stderr and hasattr(sys.stderr, 'reconfigure'):
    try:
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

from flask import Flask, render_template, send_from_directory, jsonify, request, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_socketio import SocketIO
from sqlalchemy import event, text

from .config import Config
from .auth import require_role, verify_pairing_token, get_current_user_role

# تهيئة إضافات التطبيق الأساسية
db = SQLAlchemy()
socketio = SocketIO()


def backup_database(db_path: str, instance_dir: str):
    """إنشاء نسخة احتياطية آمنة ومؤرخة من قاعدة البيانات قبل أي عملية تشغيل أو تعديل"""
    try:
        if os.path.exists(db_path) and os.path.getsize(db_path) > 0:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = os.path.join(instance_dir, f"game_backup_{timestamp}.db")
            initial_backup = os.path.join(instance_dir, "game_backup_initial.db")

            # الاحتفاظ بنسخة أساسية أولى إذا لم تكن موجودة
            if not os.path.exists(initial_backup):
                shutil.copy2(db_path, initial_backup)

            # إنشاء نسخة احتياطية للجلسة الحالية
            shutil.copy2(db_path, backup_file)
            print(f"📦 [نسخ احتياطي] تم حفظ نسخة آمنة من قاعدة البيانات في: {backup_file}")
    except Exception as e:
        print(f"⚠️ [تحذير] تعذر إتمام النسخ الاحتياطي التلقائي: {e}")


def create_app(config_class=Config):
    """دالة مصنع التطبيق الأساسية (Application Factory) لإنشاء وضبط خادم Flask"""
    app = Flask(
        __name__,
        static_folder=config_class.STATIC_FOLDER,
        template_folder=config_class.TEMPLATE_FOLDER
    )

    # تحميل الإعدادات
    app.config.from_object(config_class)

    # ترويسات الأمان ومنع التخزين المؤقت للصفحات + حقن النسخة الفرنسية تلقائياً عند تفعيل وضع فرنسا
    @app.after_request
    def add_security_headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        if 'text/html' in response.headers.get('Content-Type', ''):
            response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
            response.headers['Pragma'] = 'no-cache'
            response.headers['Expires'] = '0'

            try:
                is_fr = (
                    request.path == '/fr'
                    or request.path.startswith('/fr/')
                    or request.args.get('edition', '').lower() == 'fr'
                    or session.get('edition') == 'fr'
                    or str(getattr(config_class, 'APP_EDITION', 'ar')).lower() == 'fr'
                )
                skip_endpoints = {'index', 'presentation_page', 'serve_guide', 'static'}
                if is_fr and response.status_code == 200 and request.endpoint not in skip_endpoints:
                    response.direct_passthrough = False
                    html = response.get_data(as_text=True)
                    if 'fr_edition.js' not in html and '</head>' in html:
                        html = html.replace('<html lang="ar" dir="rtl"', '<html lang="fr" dir="ltr"', 1)
                        html = html.replace('lang="ar" dir="rtl"', 'lang="fr" dir="ltr"', 1)
                        html = html.replace('</head>', '    <script src="/static/fr_edition.js"></script>\n</head>', 1)
                        response.set_data(html)
            except Exception:
                pass
        return response

    # تكوين مشاركة الموارد (CORS)
    CORS(app, resources={
        r"/api/*": {
            "origins": config_class.ALLOWED_ORIGINS,
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization", "X-Auth-PIN", "Accept"],
            "supports_credentials": True,
            "max_age": 86400
        },
        r"/auth/*": {
            "origins": config_class.ALLOWED_ORIGINS,
            "methods": ["GET", "POST", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization", "Accept"],
            "supports_credentials": True
        }
    })

    # تهيئة قاعدة البيانات والإضافات
    db_uri = app.config.get('SQLALCHEMY_DATABASE_URI', '')
    if str(db_uri).startswith('sqlite'):
        app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
            'pool_pre_ping': True,
            'connect_args': {
                'check_same_thread': False,
                'timeout': 30
            }
        }

    db.init_app(app)
    socketio.init_app(
        app,
        cors_allowed_origins=config_class.ALLOWED_ORIGINS + ["*"],
        async_mode=config_class.SOCKETIO_ASYNC_MODE,
        logger=config_class.SOCKETIO_LOGGER,
        engineio_logger=config_class.SOCKETIO_ENGINEIO_LOGGER
    )

    # إعداد قاعدة البيانات ودعم Supabase PostgreSQL و SQLite
    with app.app_context():
        is_sqlite = db.engine.dialect.name == 'sqlite'

        if is_sqlite:
            # نسخ احتياطي تلقائي قبل التهيئة (بيئة SQLite فقط)
            try:
                instance_folder = os.path.dirname(config_class.DB_PATH)
                backup_database(str(config_class.DB_PATH), str(instance_folder))
            except Exception:
                pass

            # تفعيل وضع WAL في SQLite لمنع مشاكل قفل قاعدة البيانات أثناء تزامن المتسابقين
            @event.listens_for(db.engine, "connect")
            def set_sqlite_pragma(dbapi_connection, connection_record):
                try:
                    cursor = dbapi_connection.cursor()
                    cursor.execute("PRAGMA journal_mode=WAL")
                    cursor.execute("PRAGMA synchronous=NORMAL")
                    cursor.execute("PRAGMA busy_timeout=30000")
                    cursor.close()
                except Exception:
                    pass
        else:
            print("🐘 [قاعدة البيانات] تم الاتصال بنجاح بقاعدة بيانات Supabase PostgreSQL السحابية.")

        # استيراد النماذج وإنشاء الجداول غير الموجودة
        from .models import Room, Player, Answer, Quote, Game, Institution, SystemSetting, RenewalRequest
        db.create_all()

        # فحص وتحديث هيكل الجداول بشكل آمن ومكتمل (Comprehensive Auto-migration)
        try:
            if is_sqlite:
                with db.engine.connect() as conn:
                    # 1. ترقية جدول المقولات quote
                    q_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(quote)")).fetchall()}
                    if 'quote' in q_cols and 'text' not in q_cols:
                        conn.execute(text("ALTER TABLE quote ADD COLUMN text VARCHAR(500)"))
                        conn.execute(text("UPDATE quote SET text = quote WHERE text IS NULL OR text = ''"))
                    elif 'text' not in q_cols:
                        conn.execute(text("ALTER TABLE quote ADD COLUMN text VARCHAR(500) DEFAULT ''"))
    
                    if 'language' not in q_cols:
                        conn.execute(text("ALTER TABLE quote ADD COLUMN language VARCHAR(2) DEFAULT 'ar'"))
                    if 'category' not in q_cols:
                        conn.execute(text("ALTER TABLE quote ADD COLUMN category VARCHAR(50) DEFAULT 'عام'"))
                    if 'author' not in q_cols:
                        conn.execute(text("ALTER TABLE quote ADD COLUMN author VARCHAR(100) DEFAULT 'حكمة'"))
                    if 'age_group' not in q_cols:
                        conn.execute(text("ALTER TABLE quote ADD COLUMN age_group VARCHAR(20) DEFAULT 'kids'"))
                    if 'is_active' not in q_cols:
                        conn.execute(text("ALTER TABLE quote ADD COLUMN is_active BOOLEAN DEFAULT 1"))
                    if 'likes_count' not in q_cols:
                        conn.execute(text("ALTER TABLE quote ADD COLUMN likes_count INTEGER DEFAULT 0"))
                    if 'views_count' not in q_cols:
                        conn.execute(text("ALTER TABLE quote ADD COLUMN views_count INTEGER DEFAULT 0"))
                    if 'educational_level' not in q_cols:
                        conn.execute(text("ALTER TABLE quote ADD COLUMN educational_level VARCHAR(50) DEFAULT 'التعليم المتوسط والابتدائي'"))
                    if 'created_at' not in q_cols:
                        conn.execute(text("ALTER TABLE quote ADD COLUMN created_at DATETIME"))
                        conn.execute(text("UPDATE quote SET created_at = CURRENT_TIMESTAMP WHERE created_at IS NULL"))
    
                    # ضمان عدم وجود قيم خالية (NULL) في الحقول الأساسية لجدول المقولات
                    conn.execute(text("UPDATE quote SET is_active = 1 WHERE is_active IS NULL"))
                    conn.execute(text("UPDATE quote SET likes_count = 0 WHERE likes_count IS NULL"))
                    conn.execute(text("UPDATE quote SET views_count = 0 WHERE views_count IS NULL"))
                    conn.execute(text("UPDATE quote SET language = 'ar' WHERE language IS NULL OR language = ''"))
                    conn.execute(text("UPDATE quote SET category = 'عام' WHERE category IS NULL OR category = ''"))
                    conn.execute(text("UPDATE quote SET author = 'حكمة' WHERE author IS NULL OR author = ''"))
                    conn.execute(text("UPDATE quote SET age_group = 'kids' WHERE age_group IS NULL OR age_group = ''"))
                    conn.execute(text("UPDATE quote SET educational_level = 'التعليم المتوسط والابتدائي' WHERE educational_level IS NULL OR educational_level = ''"))
                    if 'quote' in q_cols:
                        conn.execute(text("UPDATE quote SET text = quote WHERE (text IS NULL OR text = '') AND (quote IS NOT NULL AND quote != '')"))
    
                    # 2. ترقية جدول الغرف room
                    r_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(room)")).fetchall()}
                    if 'room_name' not in r_cols:
                        conn.execute(text("ALTER TABLE room ADD COLUMN room_name VARCHAR(100) DEFAULT ''"))
                    if 'quote' not in r_cols:
                        conn.execute(text("ALTER TABLE room ADD COLUMN quote VARCHAR(500) DEFAULT ''"))
                    if 'target_word' not in r_cols:
                        conn.execute(text("ALTER TABLE room ADD COLUMN target_word VARCHAR(50) DEFAULT ''"))
                    if 'scrambled_letters' not in r_cols:
                        conn.execute(text("ALTER TABLE room ADD COLUMN scrambled_letters VARCHAR(200) DEFAULT ''"))
                    if 'letter_order' not in r_cols:
                        conn.execute(text("ALTER TABLE room ADD COLUMN letter_order JSON DEFAULT '{}'"))
                    if 'language' not in r_cols:
                        conn.execute(text("ALTER TABLE room ADD COLUMN language VARCHAR(2) DEFAULT 'ar'"))
                    if 'institution' not in r_cols:
                        conn.execute(text("ALTER TABLE room ADD COLUMN institution VARCHAR(150) DEFAULT ''"))
                    if 'activity' not in r_cols:
                        conn.execute(text("ALTER TABLE room ADD COLUMN activity VARCHAR(150) DEFAULT ''"))
                    if 'host_name' not in r_cols:
                        conn.execute(text("ALTER TABLE room ADD COLUMN host_name VARCHAR(100) DEFAULT ''"))
                    if 'created_at' not in r_cols:
                        conn.execute(text("ALTER TABLE room ADD COLUMN created_at DATETIME"))
                        conn.execute(text("UPDATE room SET created_at = CURRENT_TIMESTAMP WHERE created_at IS NULL"))
    
                    # 3. ترقية جدول الإجابات answer
                    a_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(answer)")).fetchall()}
                    if 'room_code' not in a_cols:
                        conn.execute(text("ALTER TABLE answer ADD COLUMN room_code VARCHAR(6)"))
                    if 'calculated_price' not in a_cols:
                        conn.execute(text("ALTER TABLE answer ADD COLUMN calculated_price INTEGER DEFAULT 0"))
                    if 'final_score' not in a_cols:
                        conn.execute(text("ALTER TABLE answer ADD COLUMN final_score INTEGER DEFAULT 0"))
                    if 'is_valid' not in a_cols:
                        conn.execute(text("ALTER TABLE answer ADD COLUMN is_valid BOOLEAN DEFAULT 0"))
                    if 'uses_valid_letters' not in a_cols:
                        conn.execute(text("ALTER TABLE answer ADD COLUMN uses_valid_letters BOOLEAN DEFAULT 0"))
                    if 'language' not in a_cols:
                        conn.execute(text("ALTER TABLE answer ADD COLUMN language VARCHAR(10) DEFAULT 'ar'"))
                    if 'scrambled_letters' not in a_cols:
                        conn.execute(text("ALTER TABLE answer ADD COLUMN scrambled_letters VARCHAR(100) DEFAULT ''"))
                    if 'player_rank' not in a_cols:
                        conn.execute(text("ALTER TABLE answer ADD COLUMN player_rank INTEGER"))
                    if 'is_winner' not in a_cols:
                        conn.execute(text("ALTER TABLE answer ADD COLUMN is_winner BOOLEAN DEFAULT 0"))
                    if 'is_word_accepted' not in a_cols:
                        conn.execute(text("ALTER TABLE answer ADD COLUMN is_word_accepted BOOLEAN"))
                    if 'is_price_correct' not in a_cols:
                        conn.execute(text("ALTER TABLE answer ADD COLUMN is_price_correct BOOLEAN"))
                    if 'created_at' not in a_cols:
                        conn.execute(text("ALTER TABLE answer ADD COLUMN created_at DATETIME DEFAULT CURRENT_TIMESTAMP"))
    
                    # 4. ترقية جدول اللاعبين player
                    p_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(player)")).fetchall()}
                    if 'email' not in p_cols:
                        conn.execute(text("ALTER TABLE player ADD COLUMN email VARCHAR(100)"))
                    if 'created_at' not in p_cols:
                        conn.execute(text("ALTER TABLE player ADD COLUMN created_at DATETIME DEFAULT CURRENT_TIMESTAMP"))
    
                    # 5. ترقية وضمان وجود جدول المؤسسات institution
                    conn.execute(text("""
                        CREATE TABLE IF NOT EXISTS institution (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            name VARCHAR(150) NOT NULL,
                            type VARCHAR(50) NOT NULL DEFAULT 'educational',
                            username VARCHAR(100) UNIQUE NOT NULL,
                            password_hash VARCHAR(255) NOT NULL,
                            email VARCHAR(120) DEFAULT '',
                            role VARCHAR(50) NOT NULL DEFAULT 'teacher',
                            validity_days INTEGER DEFAULT 10,
                            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                        )
                    """))

                    # فحص حقل validity_days في institution
                    inst_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(institution)")).fetchall()}
                    if 'validity_days' not in inst_cols:
                        conn.execute(text("ALTER TABLE institution ADD COLUMN validity_days INTEGER DEFAULT 10"))

                    # 6. ترقية وضمان وجود جدول استمارات تجديد التسجيل renewal_request
                    conn.execute(text("""
                        CREATE TABLE IF NOT EXISTS renewal_request (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            institution_id INTEGER,
                            institution_name VARCHAR(150) NOT NULL,
                            host_name VARCHAR(100) DEFAULT '',
                            email VARCHAR(120) DEFAULT '',
                            requested_days INTEGER DEFAULT 10,
                            message TEXT,
                            status VARCHAR(50) DEFAULT 'pending',
                            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                        )
                    """))
    
                    conn.commit()
                print("✅ [قاعدة البيانات] تم التحقق من سلامة واكتمال جميع حقول الجداول بنجاح.")
            else:
                with db.engine.connect() as conn:
                    # تحرير القيود الخارجية القديمة المرتبطة بـ game.id للسماح بحفظ غرف المسابقة المتعددة بأمان
                    try:
                        conn.execute(text("ALTER TABLE player DROP CONSTRAINT IF EXISTS player_game_id_fkey"))
                        conn.execute(text("ALTER TABLE answer DROP CONSTRAINT IF EXISTS answer_game_id_fkey"))
                    except Exception as fk_err:
                        print(f"ℹ️ [ملاحظة في تحرير قيود المفاتيح]: {fk_err}")

                    conn.execute(text("ALTER TABLE room ADD COLUMN IF NOT EXISTS activity VARCHAR(150) DEFAULT ''"))
                    conn.execute(text("ALTER TABLE room ADD COLUMN IF NOT EXISTS host_name VARCHAR(100) DEFAULT ''"))
                    conn.execute(text("ALTER TABLE institution ADD COLUMN IF NOT EXISTS validity_days INTEGER DEFAULT 10"))
                    conn.execute(text("""
                        CREATE TABLE IF NOT EXISTS renewal_request (
                            id SERIAL PRIMARY KEY,
                            institution_id INTEGER,
                            institution_name VARCHAR(150) NOT NULL,
                            host_name VARCHAR(100) DEFAULT '',
                            email VARCHAR(120) DEFAULT '',
                            requested_days INTEGER DEFAULT 10,
                            message TEXT,
                            status VARCHAR(50) DEFAULT 'pending',
                            created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                        )
                    """))
                    # مزامنة تسلسلات SERIAL لجميع الجداول في PostgreSQL لمنع خطأ UniqueViolation (Key id already exists)
                    for tbl in ('institution', 'quote', 'room', 'player', 'answer', 'game', 'renewal_request'):
                        try:
                            conn.execute(text(
                                f"SELECT setval(pg_get_serial_sequence('{tbl}', 'id'), COALESCE((SELECT MAX(id) FROM {tbl}), 0) + 1, false)"
                            ))
                        except Exception as seq_err:
                            print(f"ℹ️ [ملاحظة مزامنة التسلسل لجدول {tbl}]: {seq_err}")
                    conn.commit()
                print("🐘 [Supabase PostgreSQL] تم التحقق من سلامة الجداول وحقول التجديد وصلاحية المؤسسة بنجاح.")
        except Exception as mig_err:
            print(f"ℹ️ [ملاحظة في تحديث هيكل الجداول] {mig_err}")

        # حقن وتحديث مكتبة المقولات التربوية الثلاثين + البنك البيداغوجي الفرنسي
        try:
            from .quotes_data import seed_quotes
            seed_quotes(db, Quote)
        except Exception as seed_err:
            print(f"⚠️ [تحذير عند حقن المقولات] {seed_err}")
        try:
            from .quotes_fr_france import seed_france_quotes
            seed_france_quotes(db, Quote)
        except Exception as seed_fr_err:
            print(f"⚠️ [تحذير عند حقن مقولات فرنسا] {seed_fr_err}")

        # مزامنة وتأمين حفظ البيانات في ملفات JSON التلقائية (فقط لوضع SQLite المحلي لتفادي استهلاك Egress على PostgreSQL السحابي)
        if not Config.IS_POSTGRES:
            try:
                from .storage import sync_json_to_db, sync_db_to_json
                models_dict = {
                    'Institution': Institution,
                    'Quote': Quote,
                    'Room': Room,
                    'Player': Player,
                    'Answer': Answer,
                    'Game': Game
                }
                sync_json_to_db(db.session, models_dict)
                sync_db_to_json(db.session, models_dict)
                print("💾 [خدمة تخزين JSON] تم تفعيل المزامنة المزدوجة التلقائية بنجاح.")
            except Exception as json_sync_err:
                print(f"⚠️ [تحذير مزامنة JSON]: {json_sync_err}")
        else:
            print("🐘 [PostgreSQL السحابي] تم تخطي مزامنة JSON التلقائية عند التشغيل لتقليل استهلاك النطاق الترددي (Egress).")

    # تسجيل المخططات (Blueprints)
    from .api_routes import api_blueprint
    from .auth_routes import auth_blueprint

    app.register_blueprint(api_blueprint)
    app.register_blueprint(auth_blueprint)

    # تسجيل مخطط استوديو البث التلفزيوني (TV Show Studio)
    try:
        from tv_studio.app import tv_bp, init_tv_socketio
        app.register_blueprint(tv_bp)
        init_tv_socketio(socketio)
        print("📺 [استوديو التلفزيون] تم تفعيل منصة البث المباشر وقناة المتسابقين (/tv) بنجاح.")
    except Exception as tv_init_err:
        print(f"⚠️ [تحذير عند تفعيل استوديو التلفزيون]: {tv_init_err}")

    # تسجيل أحداث SocketIO التفاعلية
    from .sockets import register_socket_events
    register_socket_events(socketio)

    # ==========================================================================
    # مسارات قوالب واجهات المستخدم (Template Frontend Views)
    # مع دعم النسخة الفرنسية الكاملة (/fr/* أو APP_EDITION=fr)
    # ==========================================================================

    def _resolve_edition() -> str:
        req_ed = (request.args.get('edition') or request.args.get('lang') or '').strip().lower()
        if req_ed in ('fr', 'ar'):
            session['edition'] = req_ed
            return req_ed
        if request.path == '/fr' or request.path.startswith('/fr/'):
            session['edition'] = 'fr'
            return 'fr'
        sess_ed = (session.get('edition') or '').strip().lower()
        if sess_ed in ('fr', 'ar'):
            return sess_ed
        cfg_ed = str(getattr(config_class, 'APP_EDITION', 'ar')).strip().lower()
        return 'fr' if cfg_ed == 'fr' else 'ar'

    @app.context_processor
    def inject_edition_context():
        ed = _resolve_edition()
        return {
            'edition': ed,
            'is_fr_edition': (ed == 'fr'),
            'fr_prefix': '/fr' if ed == 'fr' else ''
        }

    @app.route('/')
    @app.route('/start')
    @app.route('/welcome')
    @app.route('/fr')
    @app.route('/fr/start')
    @app.route('/fr/welcome')
    def index():
        """الصفحة الرئيسية: صفحة البداية واختيار المؤسسة وتحديد المشرف"""
        if _resolve_edition() == 'fr':
            return render_template('fr/start_fr.html')
        return render_template('start.html')

    @app.route('/presentation')
    @app.route('/promo')
    @app.route('/landing')
    @app.route('/fr/presentation')
    @app.route('/fr/promo')
    @app.route('/fr/landing')
    def presentation_page():
        """الصفحة الترويجية والتسويقية الرسمية المستقلة لمنصة الكلمة الذهبية (صفحة عامة غير محمية)"""
        return render_template('presentation.html')

    @app.route('/video-guide')
    @app.route('/storyboard')
    @app.route('/video-walkthrough')
    @app.route('/fr/video-guide')
    @app.route('/fr/storyboard')
    def video_guide_page():
        """دليل محاكاة اللعبة المصوّر (Storyboard & Video Simulation) المخصص لصناعة الفيديو"""
        return render_template('video_guide.html')

    @app.route('/control-panel')
    @app.route('/host')
    @app.route('/fr/control-panel')
    @app.route('/fr/host')
    @require_role(['admin', 'host'], page_route=True)
    def control_panel():
        """الواجهة الشاملة لقيادة المنصة (خاصة بالمدير العام ومقدم البرنامج)"""
        return render_template('control_panel.html')

    @app.route('/institution')
    @app.route('/institution-dashboard')
    @app.route('/dashboard')
    @app.route('/fr/institution')
    @app.route('/fr/institution-dashboard')
    @app.route('/fr/dashboard')
    @require_role(['admin', 'host', 'teacher', 'institution'], page_route=True)
    def institution_dashboard():
        """واجهة القيادة الخاصة بالمؤسسة المشرفة على المسابقة"""
        return render_template('institution_dashboard.html')

    @app.route('/player')
    @app.route('/fr/player')
    def player_page():
        """واجهة هاتف المتسابق — تتطلب إما تسجيل دخول نشط أو كود غرفة صحيح في قاعدة البيانات"""
        ed = _resolve_edition()
        current_role = get_current_user_role()
        room_code = request.args.get('room', '').strip().upper()
        if current_role != 'guest':
            return render_template('player.html')
        if room_code:
            from .models import Room
            room = Room.query.filter_by(room_code=room_code).first()
            if room:
                if (room.language or '').lower() == 'fr' and ed != 'fr' and request.args.get('edition') != 'ar':
                    session['edition'] = 'fr'
                return render_template('player.html')
        return redirect('/fr' if ed == 'fr' else '/')

    @app.route('/remote')
    @app.route('/teacher')
    @app.route('/fr/remote')
    @app.route('/fr/teacher')
    @require_role(['admin', 'host', 'teacher'], page_route=True)
    def remote_page():
        """جهاز تحكم الأستاذ والمقدم المتنقل بالهاتف"""
        return render_template('remote.html')

    @app.route('/players-gallery')
    @app.route('/fr/players-gallery')
    @require_role(['admin', 'host', 'teacher'], page_route=True)
    def players_gallery():
        """صالة العرض الكبرى ولجنة التحكيم"""
        return render_template('players_gallery.html')

    @app.route('/display')
    @app.route('/display/<int:game_id>')
    @app.route('/fr/display')
    @app.route('/fr/display/<int:game_id>')
    @require_role(['admin', 'host', 'teacher', 'display'], page_route=True)
    def display_page(game_id=None):
        """شاشة العرض المباشر على التلفزيون أو المسرح مع دعم كامل للمقولات والغرف من قاعدة البيانات"""
        from .game_logic import scramble_word, get_letter_images, get_letter_order
        from .models import Game, Room, Quote

        if game_id:
            game = Game.query.get(game_id)
            if game:
                scrambled = list(game.scrambled_letters)
                return render_template(
                    'display.html',
                    game_id=game.id,
                    quote=game.quote,
                    scrambled_letters=scrambled,
                    letter_images=get_letter_images(game.scrambled_letters, game.language),
                    letter_order=get_letter_order(game.scrambled_letters, game.language),
                    language=game.language,
                    target_word=game.target_word
                )

        # استخراج المعاملات الممررة في الرابط
        room_code = request.args.get('room', '').strip().upper()
        quote_id = request.args.get('quote_id') or request.args.get('id')
        scrambled = request.args.get('scrambled', '')
        quote = request.args.get('quote', '')
        language = request.args.get('language', 'ar')
        target_word = request.args.get('target', '')

        # 1. إذا تم تمرير رمز الغرفة، نسترجع بيانات الغرفة المحفوظة في قاعدة البيانات
        if room_code:
            room = Room.query.filter_by(room_code=room_code).first()
            if room:
                quote = room.quote or quote
                language = room.language or language
                target_word = room.target_word or target_word
                if room.scrambled_letters:
                    scrambled = room.scrambled_letters

        # 2. إذا تم تمرير معرّف المقولة، نسترجع نص المقولة من قاعدة البيانات
        elif quote_id and str(quote_id).isdigit():
            q = Quote.query.get(int(quote_id))
            if q:
                quote = q.text or quote
                language = q.language or language

        scrambled_letters = list(scrambled) if scrambled else []
        letter_images = get_letter_images(scrambled, language) if scrambled else []
        letter_order = get_letter_order(scrambled, language) if scrambled else {}

        return render_template(
            'display.html',
            game_id=0,
            quote=quote,
            scrambled_letters=scrambled_letters,
            letter_images=letter_images,
            letter_order=letter_order,
            language=language,
            target_word=target_word
        )

    @app.route('/create-newgame')
    @app.route('/fr/create-newgame')
    @require_role(['admin', 'host'], page_route=True)
    def create_newgame():
        """شاشة إنشاء مقولات وألعاب جديدة"""
        return render_template('create_game.html')

    @app.route('/team-leaders')
    @app.route('/fr/team-leaders')
    @require_role(['admin', 'host', 'teacher'], page_route=True)
    def team_leaders():
        """عجلة اختيار رؤساء وقادة الفرق التفاعلية"""
        return render_template('team-leaders.html')

    @app.route('/admin')
    @app.route('/fr/admin')
    @require_role(['admin'], page_route=True)
    def admin_page():
        """لوحة إدارة قاعدة البيانات والمحتوى (مقتصرة على المسؤول العام فقط)"""
        return render_template('admin.html')

    @app.route('/test-api')
    @app.route('/fr/test-api')
    @require_role(['admin'], page_route=True)
    def test_api():
        """صفحة اختبار الـ APIs"""
        return render_template('test_api.html')

    @app.route('/health')
    def root_health():
        """نقطة مراقبة صحة النظام المباشرة"""
        from .api_routes import health_check
        return health_check()

    @app.route('/guide')
    @app.route('/guide/')
    @app.route('/guide/<path:page>')
    @app.route('/fr/guide')
    @app.route('/fr/guide/')
    @app.route('/fr/guide/<path:page>')
    @require_role(['admin', 'host', 'teacher'], page_route=True)
    def serve_guide(page='index.html'):
        """دليل واجهات وأزرار اللعبة التفاعلي"""
        guide_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'docs', 'interfaces-guide')
        if not page or page == '':
            page = 'index.html'
        return send_from_directory(guide_dir, page)

    original_send_static = app.send_static_file
    def smart_send_static_file(filename):
        try:
            return original_send_static(filename)
        except Exception:
            if filename.startswith('audio/'):
                audio_name = filename.split('/', 1)[1]
                root_templates = os.path.join(config_class.BASE_DIR, 'templates')
                for cand in [audio_name, audio_name.lower(), audio_name.capitalize(), audio_name.title()]:
                    if os.path.exists(os.path.join(root_templates, cand)):
                        return send_from_directory(root_templates, cand)
            raise
    app.send_static_file = smart_send_static_file

    @app.route('/audio/<path:filename>')
    def serve_audio(filename):
        """تقديم الملفات الصوتية مباشرة من مجلد الصوتيات أو مجلدات القوالب مع دعم تام لتوافق التسميات"""
        dirs = [
            os.path.join(config_class.STATIC_FOLDER, 'audio'),
            os.path.join(config_class.BASE_DIR, 'templates'),
            config_class.TEMPLATE_FOLDER,
            config_class.STATIC_FOLDER
        ]
        candidates = [filename, filename.lower(), filename.capitalize(), filename.title()]
        for d in dirs:
            if not os.path.isdir(d):
                continue
            for cand in candidates:
                p = os.path.join(d, cand)
                if os.path.exists(p):
                    return send_from_directory(d, cand)
        return send_from_directory(config_class.STATIC_FOLDER, filename)

    @app.route('/templates/<path:filename>')
    def serve_template_file(filename):
        """تقديم الملفات الموضوعة في مجلد templates كالملفات الصوتية"""
        return send_from_directory(config_class.TEMPLATE_FOLDER, filename)


    # معالجات الأخطاء الموحدة
    @app.errorhandler(404)
    def not_found(error):
        if request.path.startswith('/api/'):
            return jsonify({'error': 'المورد المطلوب غير موجود', 'path': request.path}), 404
        if request.path.startswith('/static/') or request.path.startswith('/audio/'):
            return "File not found", 404
        return redirect('/fr' if _resolve_edition() == 'fr' else '/')

    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f"Internal server error: {error}")
        if request.path.startswith('/api/'):
            return jsonify({'error': 'حدث خطأ غير متوقع في الخادم'}), 500
        return jsonify({'error': 'Internal server error'}), 500

    return app