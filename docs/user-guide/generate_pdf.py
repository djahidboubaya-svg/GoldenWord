"""
سكريبت توليد ملف PDF لدليل استعمال لعبة الكلمة الذهبية
يقوم بتحويل صفحة HTML إلى ملف PDF أنيق بدقة عالية باستخدام محرك المتصفح المدمج (Microsoft Edge أو Google Chrome)
بدون الحاجة إلى تثبيت أي مكتبات خارجية إضافية.
"""

import os
import subprocess
import sys

def find_browser():
    possible_paths = [
        # Microsoft Edge
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        # Google Chrome
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        # User Local AppData
        os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Edge\Application\msedge.exe"),
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    ]
    for path in possible_paths:
        if os.path.exists(path):
            return path
    return None

def generate_pdf():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    html_path = os.path.join(current_dir, "kalima thahabia_User_Guide_AR.html")
    pdf_path = os.path.join(current_dir, "kalima thahabia_User_Guide_AR.pdf")

    if not os.path.exists(html_path):
        print(f"[خطأ] لم يتم العثور على ملف HTML: {html_path}")
        return False

    browser_exe = find_browser()
    if not browser_exe:
        print("[تنبيه] لم يتم العثور على مسار تثبيت Edge أو Chrome المباشر.")
        print("يمكنك حفظ ملف PDF فوراً بفتح ملف HTML في المتصفح والضغط على Ctrl + P ثم اختيار (حفظ كـ PDF).")
        return False

    print(f"[معلومات] جاري تحويل الدليل إلى PDF باستخدام: {browser_exe}")
    
    import tempfile
    temp_profile = tempfile.mkdtemp(prefix="edge_pdf_")
    
    cmd = [
        browser_exe,
        f"--user-data-dir={temp_profile}",
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-remote-fonts",
        "--disable-background-networking",
        "--disable-sync",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path
    ]

    try:
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=25)
        if os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 1000:
            print(f"[نجاح] تم توليد ملف PDF بنجاح بحجم {os.path.getsize(pdf_path):,} بايت!")
            print(f"المسار: {pdf_path}")
            return True
        else:
            print(f"[تنبيه] لم يكتمل التوليد عبر سطر الأوامر. تفاصيل: {result.stderr}")
            return False
    except Exception as e:
        print(f"[خطأ أثناء التوليد]: {e}")
        return False

if __name__ == "__main__":
    success = generate_pdf()
    if not success:
        sys.exit(1)
