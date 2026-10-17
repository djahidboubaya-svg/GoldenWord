import socket
import subprocess
import qrcode
import webbrowser
import os
import time

# المسار الرئيسي للمشروع (تغييره حسب موقع ملفاتك)
PROJECT_PATH = "E:/game-tv-show"

# الخدمات التي نريد تشغيلها
SERVICES = [
    {"name": "المنشط", "path": "frontend-admin-vite", "command": "npm run dev"},
    {"name": "الخادم", "path": "backend", "command": "python app.py"}
]


def get_ip():
    """الحصول على عنوان IP المحلي"""
    try:
        # طريقة حديثة للحصول على IP
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except:
        return "127.0.0.1"  # إذا فشل نستخدم العنوان المحلي


def show_qr(title, url):
    """عرض كود QR للرابط"""
    print(f"\n🎯 {title}: {url}")
    try:
        qr = qrcode.make(url)
        qr.show(title=title)
    except Exception as e:
        print(f"⚠️ خطأ في إنشاء QR: {e}")


def run_service(name, path, command):
    """تشغيل خدمة معينة"""
    try:
        full_path = os.path.join(PROJECT_PATH, path)
        subprocess.Popen(f'start cmd /k "title {name} && cd /d "{full_path}" && {command}"', shell=True)
        print(f"✓ تم تشغيل {name}")
        time.sleep(1)  # انتظار ثانية قبل التشغيل التالي
    except Exception as e:
        print(f"✗ خطأ في تشغيل {name}: {e}")


def main():
    """الوظيفة الرئيسية"""
    ip = get_ip()

    # روابط الواجهات
    admin_url = f"http://{ip}:5173"  # واجهة المنشط
    player_url = f"http://{ip}:5000/player"  # واجهة اللاعب

    print("\n🎮 روابط النظام:")
    print(f"🔹 واجهة المنشط: {admin_url}")
    print(f"🔹 واجهة اللاعب: {player_url}")

    # فتح واجهة المنشط تلقائياً
    webbrowser.open(admin_url)

    print("\n📲 أكواد QR للوصول السريع:")
    show_qr("واجهة المنشط", admin_url)
    show_qr("واجهة اللاعب", player_url)

    print("\n🚀 جاري تشغيل الخدمات...")
    for service in SERVICES:
        run_service(service["name"], service["path"], service["command"])

    print("\n✨ النظام جاهز للاستخدام!")


if __name__ == "__main__":
    main()