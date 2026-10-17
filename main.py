import os
import sys
import threading
import webbrowser
from backend import create_app, db, socketio
from backend.config import Config

app = create_app(Config)


def open_browser(port):
    import time
    time.sleep(1.5)
    url = f"http://127.0.0.1:{port}/control-panel"
    try:
        webbrowser.open(url)
        print(f"✅ تم فتح لوحة التحكم: {url}")
    except Exception as e:
        print(f"⚠️ تعذر فتح المتصفح: {e}")


if __name__ == '__main__':
    port = Config.PORT
    url = f"http://127.0.0.1:{port}"

    threading.Thread(target=open_browser, args=(port,), daemon=True).start()
    print(f"✅ خادم مسابقة الكلمة الذهبية يعمل على {url}")

    if os.environ.get('USE_WAITRESS') == '1':
        try:
            from waitress import serve
            print("🚀 تشغيل عبر خادم الإنتاج Waitress...")
            serve(app, host=Config.HOST, port=port)
        except ImportError:
            print("⚠️ Waitress غير مثبت، جاري التشغيل عبر خادم SocketIO...")
            socketio.run(app, host=Config.HOST, port=port, debug=Config.DEBUG, allow_unsafe_werkzeug=True)
    else:
        socketio.run(app, host=Config.HOST, port=port, debug=Config.DEBUG, allow_unsafe_werkzeug=True)