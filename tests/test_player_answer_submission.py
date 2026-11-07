"""
Unit & Integration Test: Player Answer Submission and Database Persistence
التحقق الشامل من إرسال إجابة المتسابق وحفظها في قاعدة البيانات
"""
import unittest
import json
from datetime import datetime

from backend import create_app, db, socketio
from backend.config import Config
from backend.models import Room, Player, Answer, Quote
from backend.game_logic import calculate_word_price, scramble_word


class TestPlayerSubmissionConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = 'test-secret-player-submit'
    SOCKETIO_ASYNC_MODE = 'threading'


class TestPlayerAnswerSubmission(unittest.TestCase):

    def setUp(self):
        self.app = create_app(TestPlayerSubmissionConfig)
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

        # إنشاء غرفة اختبارية
        self.target_word = "ذهب"
        self.room_code = "TEST01"
        self.room = Room(
            room_code=self.room_code,
            room_name="غرفة الاختبار",
            quote="الوقت من ذهب",
            target_word=self.target_word,
            scrambled_letters=scramble_word(self.target_word),
            language="ar"
        )
        db.session.add(self.room)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_full_player_submission_flow_api(self):
        """1. محاكاة مسار المتسابق بالكامل عبر API (انضمام -> إرسال إجابة -> تحقق من قاعدة البيانات)"""
        # الخطوة 1: استعلام بيانات الغرفة
        res_room = self.client.get(f'/api/rooms/{self.room_code}/game')
        self.assertEqual(res_room.status_code, 200)
        room_data = res_room.get_json()
        self.assertEqual(room_data['target_word'], self.target_word)
        self.assertTrue('scrambled_letters' in room_data)

        # الخطوة 2: انضمام المتسابق
        player_name = "يوسف الجزائري"
        res_join = self.client.post('/api/multiplayer/join', json={
            'player_name': player_name,
            'room_code': self.room_code
        })
        self.assertEqual(res_join.status_code, 200)
        join_data = res_join.get_json()
        self.assertIn('player_id', join_data)
        player_id = join_data['player_id']
        self.assertEqual(join_data['player_name'], player_name)

        # التحقق من تسجيل اللاعب في قاعدة البيانات
        player_db = db.session.get(Player, player_id)
        self.assertIsNotNone(player_db)
        self.assertEqual(player_db.name, player_name)

        # الخطوة 3: إرسال الإجابة مع السعر
        # كلمة "ذهب": ذ(9)*1 + هـ(26)*2 + ب(2)*3 = 9 + 52 + 6 = 67
        correct_price = calculate_word_price(self.target_word, "ar")
        self.assertEqual(correct_price, 67)

        res_submit = self.client.post('/api/multiplayer/submit-answer', json={
            'player_id': player_id,
            'player_name': player_name,
            'submitted_word': self.target_word,
            'suggested_price': correct_price,
            'room_code': self.room_code
        })
        self.assertEqual(res_submit.status_code, 200)
        submit_data = res_submit.get_json()
        self.assertIn('answer_id', submit_data)
        self.assertTrue(submit_data['is_valid'])
        self.assertEqual(submit_data['calculated_price'], 67)
        self.assertEqual(submit_data['score'], 67)

        # الخطوة 4: التحقق المباشر من قاعدة البيانات
        answer_id = submit_data['answer_id']
        answer_db = db.session.get(Answer, answer_id)
        self.assertIsNotNone(answer_db)
        self.assertEqual(answer_db.player_id, player_id)
        self.assertEqual(answer_db.submitted_word, self.target_word)
        self.assertEqual(answer_db.suggested_price, correct_price)
        self.assertEqual(answer_db.calculated_price, correct_price)
        self.assertTrue(answer_db.is_price_correct)
        self.assertTrue(answer_db.is_valid)
        self.assertEqual(answer_db.room_code, self.room_code)
        self.assertIsNotNone(answer_db.created_at)

        # الخطوة 5: التحقق من استرجاع الإجابة من واجهة المشرف والغرفة
        res_answers = self.client.get(f'/api/rooms/{self.room_code}/answers')
        self.assertEqual(res_answers.status_code, 200)
        answers_data = res_answers.get_json()
        answers_list = answers_data if isinstance(answers_data, list) else answers_data.get('answers', [])
        self.assertTrue(any(a['submitted_word'] == self.target_word for a in answers_list))

    def test_player_submission_via_socketio(self):
        """2. محاكاة إرسال الإجابة عبر Socket.IO والتحقق من حفظها في قاعدة البيانات"""
        player_name = "فاطمة الزهراء"
        correct_price = 67

        # تهيئة SocketIO Client
        socket_client = socketio.test_client(self.app)
        self.assertTrue(socket_client.is_connected())

        # الانضمام للغرفة
        socket_client.emit('join_game_room', {
            'room_code': self.room_code,
            'role': 'player',
            'player_name': player_name
        })

        # إرسال الإجابة
        socket_client.emit('player_submit_answer', {
            'room_code': self.room_code,
            'player_name': player_name,
            'submitted_word': self.target_word,
            'suggested_price': correct_price,
            'is_speed_bonus': True
        })

        # فحص الأحداث المستلمة
        received = socket_client.get_received()
        confirmations = [e for e in received if e['name'] == 'submission_confirmed']
        self.assertTrue(len(confirmations) > 0, "يجب أن يستلم المتسابق تأكيد استلام الإجابة submission_confirmed")
        conf_args = confirmations[0]['args'][0]
        self.assertTrue(conf_args['success'])
        self.assertEqual(conf_args['submitted_word'], self.target_word)
        self.assertEqual(conf_args['calculated_price'], correct_price)

        # التحقق من حفظها في قاعدة البيانات
        saved_answer = Answer.query.filter_by(
            room_code=self.room_code,
            submitted_word=self.target_word
        ).first()
        self.assertIsNotNone(saved_answer, "يجب حفظ الإجابة المرسلة عبر SocketIO في جدول answer")
        self.assertEqual(saved_answer.player.name, player_name)
        self.assertEqual(saved_answer.calculated_price, correct_price)
        self.assertEqual(saved_answer.suggested_price, correct_price)
        self.assertTrue(saved_answer.is_price_correct)

        socket_client.disconnect()

    def test_submission_with_incorrect_price_saves_in_db(self):
        """3. التحقق من أن الإجابة بسعر خاطئ تُحفظ أيضاً في قاعدة البيانات مع علامة is_price_correct = False"""
        player_name = "كريم"
        wrong_price = 40  # السعر الصحيح 67

        res_submit = self.client.post('/api/multiplayer/submit-answer', json={
            'player_name': player_name,
            'submitted_word': self.target_word,
            'suggested_price': wrong_price,
            'room_code': self.room_code
        })
        self.assertEqual(res_submit.status_code, 200)
        data = res_submit.get_json()
        self.assertEqual(data['score'], 0)  # لا تحسب نقاط لأن السعر خاطئ

        # التحقق من الحفظ في قاعدة البيانات الخاصة باللاعب كريم
        ans = Answer.query.join(Player).filter(Player.name == player_name, Answer.room_code == self.room_code).first()
        self.assertIsNotNone(ans)
        self.assertEqual(ans.suggested_price, 40)
        self.assertEqual(ans.calculated_price, 67)
        self.assertFalse(ans.is_price_correct)

    def test_submission_with_missing_data_returns_proper_error(self):
        """4. التحقق من معالجة الأخطاء عند إرسال بيانات غير مكتملة"""
        # كلمة فارغة
        res = self.client.post('/api/multiplayer/submit-answer', json={
            'room_code': self.room_code,
            'player_name': 'علي',
            'submitted_word': ''
        })
        self.assertEqual(res.status_code, 400)

        # كود غرفة مفقود
        res2 = self.client.post('/api/multiplayer/submit-answer', json={
            'player_name': 'علي',
            'submitted_word': 'ذهب'
        })
        self.assertEqual(res2.status_code, 400)


if __name__ == '__main__':
    unittest.main()
