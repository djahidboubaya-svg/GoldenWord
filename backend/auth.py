import functools
import os
from flask import session, request, jsonify, redirect, url_for
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from .config import Config

_PAIRING_SALT = 'golden-pairing-salt-2026'


def get_serializer() -> URLSafeTimedSerializer:
    """الحصول على محول التشفير الآمن لتوليد رموز المزامنة المؤقتة"""
    return URLSafeTimedSerializer(Config.SECRET_KEY, salt=_PAIRING_SALT)


def generate_pairing_token(room_code: str, role: str = 'teacher', institution_id: int = None) -> str:
    """توليد رمز مزامنة مشفر وموقع رقمياً (HMAC) للأجهزة المرتبطة كالهواتف والمسلاط"""
    s = get_serializer()
    payload = {
        'room': str(room_code or '').strip().upper(),
        'role': role,
        'inst_id': institution_id
    }
    return s.dumps(payload)


def verify_pairing_token(token: str, max_age: int = 86400) -> dict | None:
    """التحقق من صحة وسلامة رمز المزامنة وصلاحيته الزمنية (افتراضياً 24 ساعة)"""
    if not token:
        return None
    s = get_serializer()
    try:
        data = s.loads(token, max_age=max_age)
        return data
    except (SignatureExpired, BadSignature, Exception):
        return None


def verify_director_credentials(username: str, password: str) -> bool:
    """التحقق من بيانات اعتماد مدير المنصة العام عبر متغيرات البيئة الآمنة"""
    if not username or not password:
        return False
    expected_username = os.getenv("DIRECTOR_USERNAME") or getattr(Config, "DIRECTOR_USERNAME", "boubaaya")
    expected_password = os.getenv("DIRECTOR_PASSWORD") or getattr(Config, "DIRECTOR_PASSWORD", "Boubaaya-620312")
    if not expected_username or not expected_password:
        return False
    return (
        username.strip() == expected_username.strip() and
        password.strip() == expected_password.strip()
    )


def verify_credentials(role: str, pin: str) -> bool:
    """التحقق من رمز الدخول (PIN) للدور المطلوب"""
    if not pin:
        return False

    pin_str = str(pin).strip()
    if role == 'admin':
        return pin_str == str(Config.ADMIN_PIN)
    elif role in ('host', 'judge'):
        return pin_str in (str(Config.HOST_PIN), str(Config.ADMIN_PIN))

    return False


def get_current_user_role() -> str:
    """الحصول على الدور الحالي للمستخدم من الجلسة أو التحقق من PIN المرسل رسمياً في الترويسات"""
    role = session.get('user_role')
    if role and role != 'guest':
        return role

    # التحقق إذا كان الطلب يتضمن PIN مصادقة في الترويسة أو المعاملات
    provided_pin = request.headers.get('X-Auth-PIN') or request.args.get('pin')
    if provided_pin:
        if provided_pin == str(Config.ADMIN_PIN):
            session['user_role'] = 'admin'
            return 'admin'
        elif provided_pin == str(Config.HOST_PIN):
            session['user_role'] = 'host'
            return 'host'

    return 'guest'


def is_authenticated_for(allowed_roles) -> bool:
    """التحقق مما إذا كان المستخدم مسجلاً ويملك الدور المطلوب"""
    if isinstance(allowed_roles, str):
        allowed_roles = [allowed_roles]

    if 'guest' in allowed_roles:
        return True

    current_role = get_current_user_role()
    if current_role == 'guest':
        return False

    if current_role == 'admin':
        return True  # المسؤول يملك كافة الصلاحيات

    return current_role in allowed_roles


def require_role(allowed_roles, page_route: bool = False):
    """
    ديكوريتور أمني شامل لحماية المسارات وواجهات الـ API:
    - للواجهات (page_route=True): يعيد توجيه المستخدم غير المصادق لصفحة البداية /، ويتحقق من رموز QR للمزامنة.
    - للـ APIs (page_route=False): يرجع كود 401 عند عدم المصادقة، وكود 403 عند عدم امتلاك الصلاحية المطلوبة.
    """
    if isinstance(allowed_roles, str):
        allowed_roles = [allowed_roles]

    def decorator(f):
        @functools.wraps(f)
        def decorated_function(*args, **kwargs):
            # فحص رمز المزامنة QR إذا وُجد في معاملات الرابط (للهواتف المتصلة بـ Remote أو Display)
            token = request.args.get('auth_token') or request.args.get('token')
            if token:
                pairing_data = verify_pairing_token(token)
                if pairing_data:
                    token_role = pairing_data.get('role', 'teacher')
                    session['user_role'] = token_role
                    if pairing_data.get('room'):
                        session['room_code'] = pairing_data.get('room')
                    if pairing_data.get('inst_id'):
                        session['institution_id'] = pairing_data.get('inst_id')
                    session.permanent = True

            current_role = get_current_user_role()

            # مسارات صفحات الويب
            if page_route:
                login_redirect = '/fr' if (request.path.startswith('/fr') or session.get('edition') == 'fr' or getattr(Config, 'APP_EDITION', 'ar') == 'fr') else '/'
                if current_role == 'guest':
                    return redirect(login_redirect)
                if not is_authenticated_for(allowed_roles):
                    return redirect(login_redirect)
                return f(*args, **kwargs)

            # مسارات الـ API الداخلية
            if current_role == 'guest':
                return jsonify({
                    'success': False,
                    'error': 'غير مسجل الدخول: يرجى تسجيل الدخول أولاً',
                    'required_roles': allowed_roles
                }), 401

            if not is_authenticated_for(allowed_roles):
                return jsonify({
                    'success': False,
                    'error': 'غير مصرح: ليس لديك الصلاحية الكافية لهذا الإجراء',
                    'required_roles': allowed_roles,
                    'current_role': current_role
                }), 403

            return f(*args, **kwargs)
        return decorated_function
    return decorator
