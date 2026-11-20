"""
اختبارات واجهة برمجة التطبيقات ونظام التوثيق والأدوار
API Endpoints & Authentication Unit Tests
"""

import unittest
import json
from backend import create_app, db
from backend.config import Config
from backend.models import Room, Player, Answer, Quote
from backend.auth import verify_credentials


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = 'test-secret-key-for-unit-testing'
    ADMIN_PIN = '2026'
    HOST_PIN = '2026'
    SOCKETIO_ASYNC_MODE = 'threading'


class TestApiAndAuth(unittest.TestCase):

    def setUp(self):
        """تهيئة تطبيق اختباري مع قاعدة بيانات في الذاكرة (In-Memory)"""
        self.app = create_app(TestConfig)
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        """تنظيف قاعدة البيانات بعد كل اختبار"""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_verify_credentials(self):
        """التحقق من صحة فحص الرموز السرية (PINs)"""
        self.assertTrue(verify_credentials('admin', '2026'))
        self.assertFalse(verify_credentials('admin', 'wrong_pin'))
        self.assertTrue(verify_credentials('host', '2026'))
        self.assertFalse(verify_credentials('host', '0000'))
        self.assertFalse(verify_credentials('invalid_role', '2026'))

    def test_health_check(self):
        """فحص نقطة مراقبة صحة النظام /health"""
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data['status'], 'healthy')
        self.assertIn('database', data)

    def test_auth_login_and_status(self):
        """فحص تسجيل الدخول برمز PIN وفحص حالة الجلسة وتوثيق الخروج"""
        # محاولة دخول برمز خاطئ
        res_fail = self.client.post('/auth/login', json={
            'role': 'host',
            'pin': '9999'
        })
        self.assertEqual(res_fail.status_code, 401)
        self.assertFalse(res_fail.get_json()['success'])

        # تسجيل دخول برمز صحيح
        res_ok = self.client.post('/auth/login', json={
            'role': 'host',
            'pin': '2026'
        })
        self.assertEqual(res_ok.status_code, 200)
        self.assertTrue(res_ok.get_json()['success'])
        self.assertEqual(res_ok.get_json()['role'], 'host')

        # فحص الحالة
        res_status = self.client.get('/auth/status')
        self.assertEqual(res_status.status_code, 200)
        self.assertTrue(res_status.get_json()['authenticated'])
        self.assertEqual(res_status.get_json()['role'], 'host')

        # تسجيل الخروج
        res_logout = self.client.post('/auth/logout')
        self.assertEqual(res_logout.status_code, 200)
        self.assertTrue(res_logout.get_json()['success'])

    def test_create_room_and_list(self):
        """فحص إنشاء غرفة جديدة واسترجاع قائمة الغرف النشطة"""
        # إنشاء غرفة
        res = self.client.post('/api/rooms', json={
            'title': 'نهائي مسابقة الكلمة الذهبية',
            'max_players': 10,
            'language': 'ar'
        })
        self.assertEqual(res.status_code, 201)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertIn('room', data)
        code_room = data['room']['code_room']
        self.assertTrue(len(code_room) >= 4)

        # استرجاع الغرفة المحددة
        res_get = self.client.get(f'/api/rooms/{code_room}')
        self.assertEqual(res_get.status_code, 200)
        room_data = res_get.get_json()
        self.assertTrue(room_data['success'])
        self.assertEqual(room_data['room']['title'], 'نهائي مسابقة الكلمة الذهبية')

    def test_player_registration_in_room(self):
        """فحص انضمام متسابق لغرفة المنافسة"""
        # أولاً إنشاء غرفة
        res_room = self.client.post('/api/rooms', json={'title': 'غرفة الاختبار'})
        code_room = res_room.get_json()['room']['code_room']

        # تسجيل متسابق
        res_player = self.client.post(f'/api/rooms/{code_room}/players', json={
            'player_name': 'أحمد المنصور',
            'team': 'فريق النسور'
        })
        self.assertEqual(res_player.status_code, 201)
        player_data = res_player.get_json()
        self.assertTrue(player_data['success'])
        self.assertEqual(player_data['player']['name'], 'أحمد المنصور')
        player_id = player_data['player']['id']

        # محاولة الانضمام مرة ثانية بنفس الاسم (يجب ألا تكرر المتسابق)
        res_rejoin = self.client.post(f'/api/rooms/{code_room}/players', json={
            'player_name': 'أحمد المنصور',
            'team': 'فريق النسور'
        })
        self.assertEqual(res_rejoin.status_code, 200)
        self.assertEqual(res_rejoin.get_json()['player']['id'], player_id)

    def test_submit_answer_and_scoring(self):
        """فحص إرسال إجابة المتسابق واحتساب النقاط تلقائياً"""
        # إنشاء غرفة
        res_room = self.client.post('/api/rooms', json={'title': 'غرفة الأسئلة'})
        code_room = res_room.get_json()['room']['code_room']

        # تسجيل متسابق
        res_player = self.client.post(f'/api/rooms/{code_room}/players', json={
            'player_name': 'سارة خالد'
        })
        player_id = res_player.get_json()['player']['id']

        # إرسال إجابة
        # كلمة "ذهب" قيمتها الرياضية = 67
        res_ans = self.client.post('/api/answers', json={
            'code_room': code_room,
            'player_id': player_id,
            'word': 'ذهب',
            'price': 67,
            'target_word': 'ذهب'
        })
        self.assertEqual(res_ans.status_code, 201)
        ans_data = res_ans.get_json()
        self.assertTrue(ans_data['success'])
        self.assertEqual(ans_data['answer']['score'], 67)

    def test_calculate_winner_and_leaderboard(self):
        """فحص تحديد الفائز واسترجاع لوحة المتصدرين"""
        # إنشاء غرفة
        res_room = self.client.post('/api/rooms', json={'title': 'غرفة التتويج'})
        code_room = res_room.get_json()['room']['code_room']

        # متسابق 1
        p1 = self.client.post(f'/api/rooms/{code_room}/players', json={'player_name': 'المتسابق الأول'}).get_json()['player']['id']
        # متسابق 2
        p2 = self.client.post(f'/api/rooms/{code_room}/players', json={'player_name': 'المتسابق الثاني'}).get_json()['player']['id']

        # إجابة المتسابق الأول (67 نقطة)
        self.client.post('/api/answers', json={
            'code_room': code_room,
            'player_id': p1,
            'word': 'ذهب',
            'price': 67,
            'target_word': 'ذهب'
        })

        # فحص الفائز
        res_winner = self.client.get(f'/api/rooms/{code_room}/winner')
        self.assertEqual(res_winner.status_code, 200)
        winner_data = res_winner.get_json()
        self.assertTrue(winner_data['success'])
        self.assertIsNotNone(winner_data['winner'])
        self.assertEqual(winner_data['winner']['name'], 'المتسابق الأول')
        self.assertEqual(winner_data['winner']['score'], 67)

    def test_promotional_landing_page(self):
        """فحص مسارات الصفحة الترويجية المستقلة /presentation و /promo والتأكد من سلامة المحتوى والروابط"""
        for endpoint in ['/presentation', '/promo', '/landing']:
            res = self.client.get(endpoint)
            self.assertEqual(res.status_code, 200, f"Endpoint {endpoint} should return 200")
            html = res.data.decode('utf-8')
            # فحص العنوان والشعار
            self.assertIn('الكلمة الذهبية', html)
            self.assertIn('GOLDEN WORD', html)
            # فحص عبارة الهيرو الرسمية
            self.assertIn('حين يصبح التعلم متعة والتنافس وسيلة للتميز', html)
            # فحص رابط النشر الرسمي على Render
            self.assertIn('https://goldenword.onrender.com', html)
            # فحص دعم اللغات الثلاث
            self.assertIn('data-lang="ar"', html)
            self.assertIn('data-lang="fr"', html)
            self.assertIn('data-lang="en"', html)
            # فحص الخطوات الثلاث
            self.assertIn('أنشئ غرفة المسابقة', html)
            self.assertIn('أشرك التلاميذ', html)
            self.assertIn('انطلق التحدي', html)
            # فحص بريد وهاتف التواصل
            self.assertIn('boubaaya5@gmail.com', html)
            self.assertIn('0776301974', html)


if __name__ == '__main__':
    unittest.main()
