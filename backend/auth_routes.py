from flask import Blueprint, request, jsonify, session, redirect, url_for
from .auth import verify_credentials, verify_director_credentials, get_current_user_role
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
        session.clear()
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


@auth_blueprint.route('/director-login', methods=['POST'])
def director_login():
    """تسجيل دخول مدير المنصة العام وتعيين الجلسة بصلاحية مسؤول كاملة"""
    data = request.get_json() or {}
    username = str(data.get('username', '')).strip()
    password = str(data.get('password', '')).strip()

    if not username or not password:
        return jsonify({
            'success': False,
            'error': 'اسم المستخدم وكلمة المرور مطلوبان'
        }), 400

    if verify_director_credentials(username, password):
        session.clear()
        session['user_role'] = 'admin'
        session['is_director'] = True
        session.permanent = True
        return jsonify({
            'success': True,
            'message': 'تم تسجيل دخول مدير المنصة بنجاح',
            'role': 'admin'
        })

    return jsonify({
        'success': False,
        'error': 'اسم المستخدم أو كلمة المرور غير صحيحة'
    }), 401


@auth_blueprint.route('/status', methods=['GET'])
def auth_status():
    """التحقق من حالة المصادقة والصلاحية الحالية للجلسة"""
    current_role = get_current_user_role()
    return jsonify({
        'authenticated': current_role != 'guest',
        'role': current_role
    })


@auth_blueprint.route('/logout', methods=['POST', 'GET'])
def logout():
    """تسجيل الخروج الكامل ومسح كافة بيانات الجلسة"""
    session.clear()
    if request.method == 'GET' and ('text/html' in request.headers.get('Accept', '') or not request.is_json):
        return redirect(url_for('index'))
    return jsonify({
        'success': True,
        'message': 'تم تسجيل الخروج بنجاح'
    })
