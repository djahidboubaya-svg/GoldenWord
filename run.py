"""
Golden One - Game TV Show (الكلمة الذهبية)
نقطة الانطلاق الرئيسية لتشغيل المشروع
"""
import sys
import os
import socket
import threading
from pathlib import Path

# إضافة مسار المشروع إلى مسارات البحث
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app import app, socketio, Config, open_browser

if __name__ == '__main__':
    port = Config.PORT
    try:
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
    except Exception:
        local_ip = "127.0.0.1"

    print("=" * 65)
    print("🎮 الكلمة الذهبية — مسابقة الألعاب التعليمية التلفزيونية")
    print("=" * 65)
    print("📡 السيرفر نشط وجاهز للربط عبر الشبكة:")
    print(f"   • صفحة البداية والترحيب: http://localhost:{port}/")
    print(f"   • واجهة قيادة المؤسسة:   http://localhost:{port}/institution")
    print(f"   • لوحة القيادة الشاملة: http://localhost:{port}/control-panel")
    print(f"   • ريموت الأستاذ بالهاتف: http://{local_ip}:{port}/remote")
    print(f"   • واجهة هاتف المتسابق:  http://{local_ip}:{port}/player")
    print(f"   • شاشة العرض المباشر:   http://localhost:{port}/display")
    print(f"   • صالة العرض والتحكيم:   http://localhost:{port}/players-gallery")
    print(f"   • عجلة قادة الفرق:      http://localhost:{port}/team-leaders")
    print(f"   • لوحة الإدارة:         http://localhost:{port}/admin")
    print(f"   • الصفحة الترويجية:    http://localhost:{port}/presentation")
    print(f"   • دليل فيديو اللعبة:   http://localhost:{port}/video-guide")
    print(f"📊 قاعدة البيانات النشطة: {Config.DB_PATH}")
    print("=" * 65)

    if not os.environ.get('WERKZEUG_RUN_MAIN') and not os.environ.get('RENDER') and not os.environ.get('NO_BROWSER'):
        threading.Thread(target=open_browser, args=(port,), daemon=True).start()

    socketio.run(
        app,
        host=Config.HOST,
        port=port,
        debug=Config.DEBUG,
        allow_unsafe_werkzeug=True
    )
