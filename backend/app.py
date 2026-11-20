"""
Golden One - Game TV Show (الكلمة الذهبية)
خادم التطبيق والمسابقات التعليمية التفاعلية
"""
import os
import sys
import time
import socket
import webbrowser
import threading

from . import create_app, socketio, db
from .config import Config
from .models import Room, Player, Answer, Quote, Game
from .game_logic import (
    calculate_word_price, scramble_word, get_letter_images,
    get_letter_order, evaluate_submission, normalize_arabic_text
)

# إنشاء تطبيق Flask عبر Application Factory
app = create_app(Config)


def open_browser(port: int):
    """فتح صفحة البداية تلقائياً بعد بدء تشغيل الخادم على الأجهزة المكتبية فقط"""
    if os.environ.get('RENDER') or os.environ.get('NO_BROWSER') or os.environ.get('CI'):
        return
    time.sleep(1.8)
    url = f"http://localhost:{port}/"
    try:
        webbrowser.open(url)
        print(f"✅ تم فتح صفحة البداية تلقائياً: {url}")
    except Exception as e:
        print(f"⚠️ تعذر فتح المتصفح تلقائياً: {e}")
        print(f"🔗 يمكنك فتح الرابط يدوياً: {url}")


if __name__ == '__main__':
    port = Config.PORT

    # استخراج عنوان IP المحلي لعرضه على الشاشة
    try:
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
    except Exception:
        local_ip = "127.0.0.1"

    print("=" * 65)
    print("🎮 الكلمة الذهبية — مسابقة الألعاب التعليمية التلفزيونية")
    print("=" * 65)
    print("📡 السيرفر نشط وجاهز للربط عبر الشبكة المحلية:")
    print(f"   • لوحة تحكم المقدم:    http://localhost:{port}/control-panel")
    print(f"   • ريموت الأستاذ بالهاتف: http://{local_ip}:{port}/remote")
    print(f"   • واجهة هاتف المتسابق: http://{local_ip}:{port}/player")
    print(f"   • شاشة العرض المباشر:  http://localhost:{port}/display")
    print(f"   • صالة العرض الكبرى:   http://localhost:{port}/players-gallery")
    print(f"   • عجلة قادة الفرق:     http://localhost:{port}/team-leaders")
    print(f"   • لوحة الإدارة:        http://localhost:{port}/admin")
    print(f"   • الصفحة الترويجية:    http://localhost:{port}/presentation")
    print(f"   • دليل فيديو اللعبة:   http://localhost:{port}/video-guide")
    print(f"📊 قاعدة البيانات النشطة: {Config.DB_PATH}")
    print("=" * 65)

    # تشغيل متصفح الويب في خيط منفصل لتفادي تجميد السيرفر
    if not os.environ.get('WERKZEUG_RUN_MAIN'):
        threading.Thread(target=open_browser, args=(port,), daemon=True).start()

    # تشغيل الخادم عبر Flask-SocketIO لدعم الاتصال الفوري
    socketio.run(
        app,
        host=Config.HOST,
        port=port,
        debug=Config.DEBUG,
        allow_unsafe_werkzeug=True
    )