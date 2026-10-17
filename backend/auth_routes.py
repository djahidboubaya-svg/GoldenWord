from flask import Blueprint, request, jsonify, session
from .auth import verify_credentials, get_current_user_role
from .config import Config

auth_blueprint = Blueprint('auth', __name__, url_prefix='/auth')


@auth_blueprint.route('/login', methods=['POST'])
def login():
    """تسجيل الدخول بدور مقدم (Host) أو مسؤول (Admin) باستخدام رمز PIN"""
    data = request.get_json() or {}
    role = data.get('role', 'host').strip().lower()
    pin = data.get('pin', '').strip()

    if not pin:
        return jsonify({
            'success': False,
            'error': 'الرجاء إدخال رمز الدخول (PIN)'
        }), 400

    if verify_credentials(role, pin):
        session['user_role'] = role
        session.permanent = True
        return jsonify({
            'success': True,
            'message': f'تم تسجيل الدخول بنجاح بصلاحية {role}',
            'role': role
        })

    return jsonify({
        'success': False,
        'error': 'رمز الدخول (PIN) غير صحيح'
    }), 401


@auth_blueprint.route('/status', methods=['GET'])
def auth_status():
    """التحقق من حالة المصادقة والصلاحية الحالية"""
    current_role = get_current_user_role()
    client_ip = request.remote_addr or ''
    is_localhost = client_ip in ('127.0.0.1', '::1', 'localhost')

    return jsonify({
        'authenticated': current_role != 'guest',
        'role': current_role,
        'is_localhost': is_localhost
    })


@auth_blueprint.route('/logout', methods=['POST', 'GET'])
def logout():
    """تسجيل الخروج وإعادة تعيين الصلاحية"""
    session['user_role'] = 'guest'
    session['logged_out'] = True
    session.pop('localhost_authorized', None)
    return jsonify({
        'success': True,
        'message': 'تم تسجيل الخروج بنجاح'
    })
