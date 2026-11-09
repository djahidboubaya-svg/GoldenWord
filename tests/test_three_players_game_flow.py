"""
Full End-to-End Simulation Test: 3 Virtual Players Complete Game Flow
اختبار شامل وتجربة كاملة للعبة بثلاثة لاعبين افتراضيين من البداية حتى التقييم والتتويج
"""
import unittest
import json
from datetime import datetime

from backend import create_app, db, socketio
from backend.config import Config
from backend.models import Room, Player, Answer, Quote
from backend.game_logic import calculate_word_price, scramble_word


class TestThreePlayersConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = 'test-secret-three-players'
    SOCKETIO_ASYNC_MODE = 'threading'


class TestThreePlayersGameFlow(unittest.TestCase):

    def setUp(self):
        self.app = create_app(TestThreePlayersConfig)
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

        # إنشاء غرفة مسابقة تجريبية
        self.room_code = "TVSHOW"
        self.target_word = "العلم"
        self.room = Room(
            room_code=self.room_code,
            room_name="مسابقة الكلمة الذهبية التجريبية",
            quote="العلم نور والجهل ظلام",
            target_word=self.target_word,
            scrambled_letters=scramble_word(self.target_word) or "م ل ع ل ا",
            language="ar"
        )
        db.session.add(self.room)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_complete_three_players_lifecycle(self):
        """
        تجربة شاملة من البداية حتى النهاية:
        1. انضمام 3 لاعبين (ياسين، سارة، أمين)
        2. انطلاق الجولة وتعميم الكلمة
        3. إرسال الإجابات والأسعار المقترحة من اللاعبين الثلاثة
        4. تقييم كل لاعب وحساب وحفظ نقطته النهائية والتأكد من إرسالها له
        5. فرز النتائج وتحديد الفائز وترتيب بقية المتسابقين
        6. إعلان الفائز الأول وإرسال الترتيب النهائي لكل لاعب
        """
        print("\n" + "=" * 65)
        print("🎮 بدء التجربة الكاملة للعبة بثلاثة لاعبين افتراضيين")
        print("=" * 65)

        # -------------------------------------------------------------
        # 1. انضمام اللاعبين الثلاثة عبر Socket.io والـ API
        # -------------------------------------------------------------
        players_data = [
            {"name": "ياسين", "word": "العلم", "price": 50, "eval_score": 95, "decision": "accepted"},
            {"name": "سارة", "word": "علم", "price": 38, "eval_score": 75, "decision": "accepted"},
            {"name": "أمين", "word": "عمل", "price": 30, "eval_score": 45, "decision": "accepted"},
        ]

        socket_clients = {}
        for p in players_data:
            # تسجيل عبر API
            res_join = self.client.post('/api/multiplayer/join', json={
                'player_name': p['name'],
                'room_code': self.room_code
            })
            self.assertEqual(res_join.status_code, 200)
            j_data = res_join.get_json()
            p['id'] = j_data.get('player_id')
            self.assertIsNotNone(p['id'])

            # اتصال عبر سوكت وانضمام للغرفة
            s_client = socketio.test_client(self.app)
            self.assertTrue(s_client.is_connected())
            s_client.emit('join_game_room', {
                'room_code': self.room_code,
                'role': 'player',
                'player_name': p['name']
            })
            socket_clients[p['name']] = s_client
            print(f"✅ [1/5] انضم المتسابق: {p['name']} (معرّف: {p['id']})")

        # التحقق من تسجيل اللاعبين الثلاثة في قاعدة البيانات
        db_players = Player.query.filter(Player.name.in_(["ياسين", "سارة", "أمين"])).all()
        self.assertEqual(len(db_players), 3)

        # -------------------------------------------------------------
        # 2. انطلاق الجولة (Start Round)
        # -------------------------------------------------------------
        host_client = socketio.test_client(self.app)
        host_client.emit('join_game_room', {'room_code': self.room_code, 'role': 'host'})
        host_client.emit('host_start_round', {
            'room_code': self.room_code,
            'duration': 60,
            'round_number': 1,
            'target_word': self.target_word
        })
        print(f"✅ [2/5] انطلقت الجولة وتم تعميم الكلمة والحروف على المتسابقين")

        # -------------------------------------------------------------
        # 3. إرسال إجابات اللاعبين الثلاثة
        # -------------------------------------------------------------
        for p in players_data:
            res_submit = self.client.post('/api/multiplayer/submit-answer', json={
                'player_id': p['id'],
                'player_name': p['name'],
                'submitted_word': p['word'],
                'suggested_price': p['price'],
                'room_code': self.room_code
            })
            self.assertEqual(res_submit.status_code, 200)

            # إشعار عبر السوكت
            socket_clients[p['name']].emit('player_submit_answer', {
                'room_code': self.room_code,
                'player_name': p['name'],
                'submitted_word': p['word'],
                'suggested_price': p['price']
            })
            print(f"📤 [3/5] أرسل المتسابق {p['name']}: كلمة '{p['word']}' بسعر مقترح {p['price']}")

        # التحقق من وجود 3 إجابات في قاعدة البيانات
        db_answers = Answer.query.filter_by(room_code=self.room_code).all()
        self.assertEqual(len(db_answers), 3)

        # -------------------------------------------------------------
        # 4. تقييم كل لاعب وحساب وحفظ نقطته النهائية
        # -------------------------------------------------------------
        print("\n📊 [4/5] تقييم الحكام وحفظ النقاط النهائية وبثها للهواتف:")
        for p in players_data:
            # تقييم وحفظ النتيجة عبر /api/save-score/<room_code>
            res_eval = self.client.post(f'/api/save-score/{self.room_code}', json={
                'player_name': p['name'],
                'submitted_word': p['word'],
                'suggested_price': p['price'],
                'final_score': p['eval_score'],
                'word_decision': p['decision'],
                'price_correct': True
            })
            self.assertEqual(res_eval.status_code, 200)
            eval_resp = res_eval.get_json()
            self.assertTrue(eval_resp.get('success'))
            self.assertEqual(eval_resp.get('final_score'), p['eval_score'])

            # فحص استلام المتسابق لحدث التقييم answer_evaluated على هاتفه
            received_events = socket_clients[p['name']].get_received()
            eval_events = [ev for ev in received_events if ev['name'] == 'answer_evaluated']
            self.assertTrue(len(eval_events) > 0, f"لم يستلم المتسابق {p['name']} إشعار التقييم")

            last_eval = eval_events[-1]['args'][0]
            self.assertEqual(last_eval['player_name'], p['name'])
            self.assertEqual(last_eval['final_score'], p['eval_score'])
            self.assertEqual(last_eval['submitted_word'], p['word'])
            self.assertTrue(last_eval['is_word_accepted'])
            print(f"   ✨ استلم {p['name']} على هاتفه: النتيجة النهائية ({last_eval['final_score']} نقطة) وحالة الكلمة (مقبولة: {last_eval['is_word_accepted']})")

        # -------------------------------------------------------------
        # 5. تحديد الفائز وإعلان الترتيب الكامل
        # -------------------------------------------------------------
        print("\n👑 [5/5] تحديد الفائزين وفرز الترتيب النهائي:")
        res_winner = self.client.post(f'/api/game/determine-winner/{self.room_code}')
        self.assertEqual(res_winner.status_code, 200)
        winner_data = res_winner.get_json()
        self.assertTrue(winner_data.get('success'))

        # التحقق من أن ياسين هو الفائز الأول بأعلى درجة (95)
        self.assertEqual(winner_data['highest_score'], 95)
        self.assertEqual(winner_data['winner']['player_name'], "ياسين")
        self.assertEqual(winner_data['winner']['final_score'], 95)

        # التحقق من قائمة الترتيب Rankings
        rankings = winner_data['rankings']
        self.assertEqual(len(rankings), 3)

        self.assertEqual(rankings[0]['player_name'], "ياسين")
        self.assertEqual(rankings[0]['rank'], 1)
        self.assertTrue(rankings[0]['is_winner'])

        self.assertEqual(rankings[1]['player_name'], "سارة")
        self.assertEqual(rankings[1]['rank'], 2)
        self.assertFalse(rankings[1]['is_winner'])

        self.assertEqual(rankings[2]['player_name'], "أمين")
        self.assertEqual(rankings[2]['rank'], 3)
        self.assertFalse(rankings[2]['is_winner'])

        # فحص استلام هواتف المتسابقين الثلاثة لحدث إعلان الفائزين والترتيب winners_announced
        for p in players_data:
            received_events = socket_clients[p['name']].get_received()
            win_events = [ev for ev in received_events if ev['name'] == 'winners_announced']
            self.assertTrue(len(win_events) > 0, f"لم يستلم المتسابق {p['name']} حدث إعلان الفائزين")
            payload = win_events[-1]['args'][0]

            self.assertEqual(payload['winner']['player_name'], "ياسين")
            self.assertEqual(len(payload['rankings']), 3)

            # استخراج ترتيب هذا اللاعب في هاتفه
            my_rank_entry = next((r for r in payload['rankings'] if r['player_name'] == p['name']), None)
            self.assertIsNotNone(my_rank_entry)

            if p['name'] == "ياسين":
                self.assertEqual(my_rank_entry['rank'], 1)
                self.assertTrue(my_rank_entry['is_winner'])
                print(f"   🏆 هاتف {p['name']}: إشعار الفائز الأول 🥇 بالمركز الأول مع الاحتفالية والكونفيتي!")
            else:
                self.assertIn(my_rank_entry['rank'], [2, 3])
                self.assertFalse(my_rank_entry['is_winner'])
                print(f"   🎖️ هاتف {p['name']}: إشعار المركز {my_rank_entry['rank']} بمجموع {my_rank_entry['final_score']} نقطة مع هوية الفائز!")

        # -------------------------------------------------------------
        # 6. فحص الاستعلام النهائي لشاشة النتائج /api/game/final-results/<room>
        # -------------------------------------------------------------
        res_final = self.client.get(f'/api/game/final-results/{self.room_code}')
        self.assertEqual(res_final.status_code, 200)
        final_json = res_final.get_json()
        self.assertTrue(final_json.get('success'))
        self.assertEqual(final_json['winner']['player_name'], "ياسين")
        self.assertEqual(len(final_json['results']), 3)

        print("=" * 65)
        print("🎉 اكتملت التجربة بنجاح تام بنسبة 100% لجميع المتسابقين!")
        print("=" * 65 + "\n")


if __name__ == '__main__':
    unittest.main()
