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

    # إعدادات قاعدة البيانات ودعم الأقراص السحابية الدائمة (Persistent Disks)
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

    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DB_PATH.resolve().as_posix()}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
        'pool_recycle': 3600,
        'connect_args': {
            'check_same_thread': False,
            'timeout': 30  # مهلة كافية لمنع أخطاء قفل قاعدة البيانات في SQLite
        }
    }

    # إعدادات الأمان
    SECRET_KEY = os.getenv("SECRET_KEY") or "golden-one-secure-production-key-2026-tv-show"
    SESSION_COOKIE_SECURE = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = timedelta(days=2)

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
    DEBUG = os.getenv("FLASK_DEBUG", "False").lower() in ("true", "1", "t")
    TESTING = os.getenv("FLASK_TESTING", "False").lower() in ("true", "1", "t")
    TEMPLATES_AUTO_RELOAD = True
    SEND_FILE_MAX_AGE_DEFAULT = 0