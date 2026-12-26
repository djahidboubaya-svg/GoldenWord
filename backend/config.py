import os
import sys
from pathlib import Path
from datetime import timedelta
from dotenv import load_dotenv

# تحميل متغيرات البيئة من ملف .env
load_dotenv()


def resource_path(relative_path: str) -> str:
    """تحديد المسارات بشكل صحيح سواء في وضع التطوير أو بعد التحزيم بـ PyInstaller"""
    if getattr(sys, "_MEIPASS", None):
        base_path = Path(sys._MEIPASS)
        candidate1 = base_path / relative_path
        candidate2 = base_path / "backend" / relative_path
        if candidate1.exists():
            return str(candidate1)
        if candidate2.exists():
            return str(candidate2)
        return str(candidate1)

    # وضع التطوير
    backend_dir = Path(__file__).resolve().parent
    if (backend_dir / relative_path).exists():
        return str(backend_dir / relative_path)
    root_dir = backend_dir.parent
    if (root_dir / relative_path).exists():
        return str(root_dir / relative_path)
    return str(backend_dir / relative_path)


class Config:
    # إعدادات المسارات الأساسية
    BASE_DIR = Path(__file__).resolve().parent.parent
    BACKEND_DIR = Path(__file__).resolve().parent
    STATIC_FOLDER = resource_path("static")
    TEMPLATE_FOLDER = resource_path("templates")
    FRONTEND_BUILD = resource_path("static")

    # إعدادات الاستضافة للشبكة المحلية والبيئة السحابية (Render)
    HOST = os.getenv("FLASK_HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT") or os.getenv("FLASK_PORT") or 5000)

    # إعدادات قاعدة البيانات ودعم Supabase PostgreSQL والأقراص السحابية الدائمة (Persistent Disks)
    if os.getenv("DATA_DIR"):
        instance_dir = Path(os.getenv("DATA_DIR"))
    elif getattr(sys, 'frozen', False):
        instance_dir = Path(sys.executable).parent / "instance"
    else:
        instance_dir = BASE_DIR / "instance"

    instance_dir.mkdir(parents=True, exist_ok=True)
    DB_PATH = instance_dir / "game.db"
    JSON_DATA_DIR = instance_dir / "json_data"
    JSON_DATA_DIR.mkdir(parents=True, exist_ok=True)

    # التحقق من وجود رابط اتصال Supabase / PostgreSQL
    raw_db_url = os.getenv("DATABASE_URL") or os.getenv("SUPABASE_DATABASE_URL")
    if raw_db_url and ("postgres://" in raw_db_url or "postgresql://" in raw_db_url):
        # SQLAlchemy 2.0 يتطلب بادئة postgresql:// بدلاً من postgres:// القديمة
        if raw_db_url.startswith("postgres://"):
            raw_db_url = raw_db_url.replace("postgres://", "postgresql://", 1)
        
        SQLALCHEMY_DATABASE_URI = raw_db_url
        IS_POSTGRES = True
        SQLALCHEMY_ENGINE_OPTIONS = {
            'pool_pre_ping': True,
            'pool_recycle': 240,
            'pool_size': int(os.getenv("DB_POOL_SIZE", "3")),
            'max_overflow': int(os.getenv("DB_MAX_OVERFLOW", "5")),
            'connect_args': {
                'sslmode': os.getenv("DB_SSLMODE", "require"),
                'connect_timeout': 15
            }
        }
    else:
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{DB_PATH.resolve().as_posix()}"
        IS_POSTGRES = False
        SQLALCHEMY_ENGINE_OPTIONS = {
            'pool_pre_ping': True,
            'pool_recycle': 3600,
            'connect_args': {
                'check_same_thread': False,
                'timeout': 30  # مهلة كافية لمنع أخطاء قفل قاعدة البيانات في SQLite
            }
        }

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # إعدادات الأمان
    SECRET_KEY = os.getenv("SECRET_KEY") or "golden-one-secure-production-key-2026-tv-show"
    SESSION_COOKIE_SECURE = bool(os.getenv("RENDER") or os.getenv("RENDER_EXTERNAL_URL") or os.getenv("SECURE_COOKIES", "").lower() in ("true", "1"))
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = timedelta(days=2)

    # حساب مدير المنصة العام (Director Credentials)
    DIRECTOR_USERNAME = os.getenv("DIRECTOR_USERNAME", "boubaaya")
    DIRECTOR_PASSWORD = os.getenv("DIRECTOR_PASSWORD", "Boubaaya-620312")

    # كلمات مرور وأكواد الوصول للمقدم والإدارة
    ADMIN_PIN = os.getenv("ADMIN_PIN", "2026")
    HOST_PIN = os.getenv("HOST_PIN", "2026")

    # إعدادات CORS
    ALLOWED_ORIGINS = [
        "*",
        "http://localhost:5000",
        "http://127.0.0.1:5000",
        "http://localhost:5173",
        "http://localhost:3000",
    ]

    ALLOWED_ORIGINS.append(f"http://{HOST}:{PORT}")
    ALLOWED_ORIGINS.append(f"http://127.0.0.1:{PORT}")
    ALLOWED_ORIGINS.append(f"http://localhost:{PORT}")

    # إضافة دومينات Render السحابية إذا توفرت
    render_external_url = os.getenv("RENDER_EXTERNAL_URL")
    if render_external_url:
        ALLOWED_ORIGINS.append(render_external_url)

    local_ips = ["192.168.1.*", "192.168.0.*", "10.0.0.*", "172.16.0.*"]
    for ip in local_ips:
        ALLOWED_ORIGINS.append(f"http://{ip}:{PORT}")

    # إعدادات SocketIO
    SOCKETIO_ASYNC_MODE = 'threading'
    SOCKETIO_LOGGER = False
    SOCKETIO_ENGINEIO_LOGGER = False

    # إعدادات API
    API_PREFIX = "/api"
    JSONIFY_PRETTYPRINT_REGULAR = True
    JSON_SORT_KEYS = False

    # إعدادات التطبيق
    APP_EDITION = os.getenv("APP_EDITION", "ar").strip().lower()  # 'ar' (النسخة الأصلية) أو 'fr' (النسخة الفرنسية)
    DEBUG = os.getenv("FLASK_DEBUG", "False").lower() in ("true", "1", "t")
    TESTING = os.getenv("FLASK_TESTING", "False").lower() in ("true", "1", "t")
    TEMPLATES_AUTO_RELOAD = True
    SEND_FILE_MAX_AGE_DEFAULT = 0
