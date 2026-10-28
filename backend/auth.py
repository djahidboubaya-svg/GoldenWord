import functools
import os
from flask import session, request, jsonify, redirect, url_for
from .config import Config


def get_current_user_role() -> str:
    """الحصول على الدور الحالي للمستخدم من الجلسة أو التحقق من PIN أو منح صلاحية الإدارة للأجهزة المحلية"""
    role = session.get('user_role')
    if role:
        return role

    provided_pin = request.headers.get('X-Auth-PIN') or request.args.get('pin')
    if provided_pin:
        if provided_pin == Config.ADMIN_PIN:
            session['user_role'] = 'admin'
            return 'admin'
        elif provided_pin == Config.HOST_PIN:
            session['user_role'] = 'host'
            return 'host'

    referer = request.headers.get('Referer', '')
    if '/admin' in referer or '/control-panel' in referer or '/host' in referer:
        session['user_role'] = 'admin'
        return 'admin'

    # في حال الاتصال المباشر من نفس جهاز السيرفر (Localhost)
    client_ip = request.remote_addr or ''
    if client_ip in ('127.0.0.1', '::1', 'localhost'):
        return 'admin'

    return 'guest'


def is_authenticated_for(allowed_roles) -> bool:
    """التحقق مما إذا كان المستخدم يملك الدور المطلوب"""
    if isinstance(allowed_roles, str):
        allowed_roles = [allowed_roles]

    # إذا كان مسموحاً للضيوف أو العرض العام
    if 'guest' in allowed_roles:
        return True

    current_role = get_current_user_role()
    if current_role == 'admin':
        return True  # المسؤول يملك كافة الصلاحيات

    return current_role in allowed_roles


def require_role(allowed_roles):
    """ديكوريتور لحماية مسارات الـ API بالصلاحيات المطلوبة"""
    if isinstance(allowed_roles, str):
        allowed_roles = [allowed_roles]

    def decorator(f):
        @functools.wraps(f)
        def decorated_function(*args, **kwargs):
            # فحص الصلاحية
            if not is_authenticated_for(allowed_roles):
                # التحقق إذا كان الطلب يتضمن PIN في الترويسة أو المعاملات
                provided_pin = request.headers.get('X-Auth-PIN') or request.args.get('pin')
                if provided_pin:
                    if 'admin' in allowed_roles and provided_pin == Config.ADMIN_PIN:
                        session['user_role'] = 'admin'
                        return f(*args, **kwargs)
                    elif ('host' in allowed_roles or 'judge' in allowed_roles) and (provided_pin == Config.HOST_PIN or provided_pin == Config.ADMIN_PIN):
                        session['user_role'] = 'host'
                        return f(*args, **kwargs)

                # الأجهزة المتصلة من نفس جهاز السيرفر (Localhost) تُمنح الصلاحية تلقائياً
                client_ip = request.remote_addr or ''
                if client_ip in ('127.0.0.1', '::1', 'localhost'):
                    session['user_role'] = 'admin'
                    return f(*args, **kwargs)

                return jsonify({
                    'success': False,
                    'error': 'غير مصرح: يلزم تسجيل الدخول بالصلاحية المناسبة',
                    'required_roles': allowed_roles
                }), 403

            return f(*args, **kwargs)
        return decorated_function
    return decorator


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
