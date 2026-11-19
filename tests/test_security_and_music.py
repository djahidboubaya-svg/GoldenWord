import sys
import os
import unittest

# Ensure the root dir is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

TEST_DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), 'test_security.db'))
os.environ['DATABASE_URL'] = f'sqlite:///{TEST_DB_PATH}'

from backend import create_app, db
from backend.models import Room, Institution
from backend.config import Config
from backend.auth import generate_pairing_token, verify_pairing_token


class SecurityAndMusicTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Configure app for testing
        cls.app = create_app()
        cls.app.config['TESTING'] = True
        cls.app.config['WTF_CSRF_ENABLED'] = False
        cls.client = cls.app.test_client()

        with cls.app.app_context():
            db.create_all()
            # Ensure a test room exists
            room = Room.query.filter_by(room_code='SECURE1').first()
            if not room:
                room = Room(room_code='SECURE1', room_name='غرفة الاختبار الآمنة', language='ar')
                db.session.add(room)
                db.session.commit()

            # Ensure a test teacher institution exists
            inst = Institution.query.filter_by(username='test_teacher').first()
            if not inst:
                inst = Institution(
                    name='مؤسسة الاختبار',
                    type='educational',
                    username='test_teacher',
                    email='test@example.com',
                    role='teacher'
                )
                inst.set_password('teacher1234')
                db.session.add(inst)
                db.session.commit()

    @classmethod
    def tearDownClass(cls):
        with cls.app.app_context():
            db.session.remove()
            db.drop_all()
        if os.path.exists(TEST_DB_PATH):
            try:
                os.remove(TEST_DB_PATH)
            except Exception:
                pass

    def test_01_anonymous_access_home(self):
        """1. Accès anonyme à la page d'accueil -> 200 OK"""
        res = self.client.get('/')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'start-wrapper', res.data)

    def test_02_anonymous_access_presentation(self):
        """2. Accès anonyme à /presentation -> 200 OK"""
        res = self.client.get('/presentation')
        self.assertEqual(res.status_code, 200)

    def test_03_anonymous_direct_access_dashboard(self):
        """3. Accès direct à /dashboard -> Refusé (302 Redirect to /)"""
        res = self.client.get('/dashboard')
        self.assertEqual(res.status_code, 302)
        self.assertTrue(res.headers['Location'].endswith('/') or res.headers['Location'] == '/')

    def test_04_anonymous_direct_access_remote(self):
        """4. Accès direct à /remote -> Refusé (302 Redirect to /)"""
        res = self.client.get('/remote')
        self.assertEqual(res.status_code, 302)

    def test_05_anonymous_direct_access_display(self):
        """5. Accès direct à /display -> Refusé (302 Redirect to /)"""
        res = self.client.get('/display')
        self.assertEqual(res.status_code, 302)

    def test_06_anonymous_direct_access_players_gallery(self):
        """6. Accès direct à /players-gallery -> Refusé (302 Redirect to /)"""
        res = self.client.get('/players-gallery')
        self.assertEqual(res.status_code, 302)

    def test_07_anonymous_direct_access_control_panel(self):
        """7. Accès direct à /control-panel -> Refusé (302 Redirect to /)"""
        res = self.client.get('/control-panel')
        self.assertEqual(res.status_code, 302)

    def test_08_anonymous_direct_access_admin_page(self):
        """8. Accès direct à /admin -> Refusé (302 Redirect to /)"""
        res = self.client.get('/admin')
        self.assertEqual(res.status_code, 302)

    def test_09_anonymous_direct_access_internal_apis(self):
        """9. Accès direct aux API internes -> Refusé (401 Unauthorized)"""
        # Test rooms API
        res1 = self.client.get('/api/rooms')
        self.assertEqual(res1.status_code, 401)
        self.assertEqual(res1.get_json().get('success'), False)

        # Test quotes API
        res2 = self.client.get('/api/quotes')
        self.assertEqual(res2.status_code, 401)

        # Test admin players API
        res3 = self.client.get('/api/admin/players')
        self.assertEqual(res3.status_code, 401)

        # Test institution data API
        res4 = self.client.get('/api/institution/data')
        self.assertEqual(res4.status_code, 401)

    def test_10_director_login_and_admin_access(self):
        """10. Connexion Directeur Général -> Accès /control-panel et /admin autorisé"""
        c = self.app.test_client()
        # Login with correct director credentials
        login_res = c.post('/auth/director-login', json={
            'username': 'boubaaya',
            'password': 'Boubaaya-620312'
        })
        self.assertEqual(login_res.status_code, 200)
        self.assertEqual(login_res.get_json().get('role'), 'admin')

        # Access /control-panel
        cp_res = c.get('/control-panel')
        self.assertEqual(cp_res.status_code, 200)

        # Access /admin
        adm_res = c.get('/admin')
        self.assertEqual(adm_res.status_code, 200)

        # Access /api/admin/players
        api_res = c.get('/api/admin/players')
        self.assertEqual(api_res.status_code, 200)

    def test_11_access_after_logout(self):
        """11. Accès après déconnexion -> Refusé (302 / 401)"""
        c = self.app.test_client()
        # Login first
        c.post('/auth/director-login', json={
            'username': 'boubaaya',
            'password': 'Boubaaya-620312'
        })
        # Check active session
        status_before = c.get('/auth/status').get_json()
        self.assertTrue(status_before.get('authenticated'))

        # Logout
        logout_res = c.post('/auth/logout')
        self.assertEqual(logout_res.status_code, 200)

        status_after = c.get('/auth/status').get_json()
        self.assertFalse(status_after.get('authenticated'))

        # Now try to access protected page
        page_res = c.get('/control-panel')
        self.assertEqual(page_res.status_code, 302)

        # Try to access protected API
        api_res = c.get('/api/rooms')
        self.assertEqual(api_res.status_code, 401)

    def test_12_teacher_permission_separation(self):
        """12. Enseignant autorisé sur sa salle mais refusé sur /admin (403/302)"""
        c = self.app.test_client()
        # Login as teacher
        t_login = c.post('/api/institution/login', json={
            'username': 'test_teacher',
            'password': 'teacher1234'
        })
        self.assertEqual(t_login.status_code, 200)

        # Teacher visits institution dashboard -> 200 OK
        inst_res = c.get('/institution')
        self.assertEqual(inst_res.status_code, 200)

        # Teacher visits remote -> 200 OK
        remote_res = c.get('/remote')
        self.assertEqual(remote_res.status_code, 200)

        # Teacher visits display -> 200 OK
        display_res = c.get('/display')
        self.assertEqual(display_res.status_code, 200)

        # Teacher accesses /api/rooms -> 200 OK
        rooms_res = c.get('/api/rooms')
        self.assertEqual(rooms_res.status_code, 200)

        # Teacher tries to access /admin page -> Refusé (redirected because role is teacher, not admin)
        admin_page_res = c.get('/admin')
        self.assertEqual(admin_page_res.status_code, 302)

        # Teacher tries to access admin-only API /api/admin/players/<id> (requires admin) -> 403 Forbidden
        admin_api_res = c.delete('/api/admin/players/999')
        self.assertEqual(admin_api_res.status_code, 403)

    def test_13_phone_pairing_token(self):
        """13. Appareil mobile avec token signé -> Autorisé sur /remote"""
        c = self.app.test_client()
        with self.app.app_context():
            token = generate_pairing_token(room_code='SECURE1', role='teacher')

        # Visit /remote with token
        res = c.get(f'/remote?auth_token={token}')
        self.assertEqual(res.status_code, 200)

        # Subsequent requests with session cookie are authenticated
        res2 = c.get('/remote')
        self.assertEqual(res2.status_code, 200)

    def test_14_algeria_music_integration(self):
        """14. Intégration de la musique Algeria 🇩🇿"""
        # Verify remote.html has Algeria 🇩🇿 option
        with open(os.path.join(os.path.dirname(__file__), '..', 'backend', 'templates', 'remote.html'), encoding='utf-8') as f:
            remote_html = f.read()
        self.assertIn('btnModalTrackAlgeria', remote_html)
        self.assertIn('Algeria 🇩🇿', remote_html)
        self.assertIn("playSelectedMusicTrack('algeria')", remote_html)

        # Verify audio_effects.js supports algeria track and error handling
        with open(os.path.join(os.path.dirname(__file__), '..', 'backend', 'static', 'audio_effects.js'), encoding='utf-8') as f:
            audio_js = f.read()
        self.assertIn('algeria.mp3', audio_js)
        self.assertIn('music_file_missing', audio_js)
        self.assertIn('setMusicVolume', audio_js)

        # Verify sockets.py broadcasts track_title Algeria 🇩🇿
        with open(os.path.join(os.path.dirname(__file__), '..', 'backend', 'sockets.py'), encoding='utf-8') as f:
            sockets_py = f.read()
        self.assertIn("algeria", sockets_py)
        self.assertIn("Algeria 🇩🇿", sockets_py)

        # Verify audio serving routes
        res_static = self.client.get('/static/audio/algeria.mp3')
        self.assertEqual(res_static.status_code, 200)

        res_audio = self.client.get('/audio/algeria.mp3')
        self.assertEqual(res_audio.status_code, 200)

    def test_15_dreams_music_and_mobile_integration(self):
        """15. Intégration de la musique Dreams 🎵 et support mobile/tablette"""
        # Verify remote.html has Dreams 🎵 option and mobile output controls
        with open(os.path.join(os.path.dirname(__file__), '..', 'backend', 'templates', 'remote.html'), encoding='utf-8') as f:
            remote_html = f.read()
        self.assertIn('btnModalTrackDreams', remote_html)
        self.assertIn('Dreams 🎵', remote_html)
        self.assertIn("playSelectedMusicTrack('dreams')", remote_html)
        self.assertIn('btnAudioTargetLocal', remote_html)
        self.assertIn('setAudioOutputTarget', remote_html)

        # Verify audio_effects.js supports dreams track and mobile unlocker
        with open(os.path.join(os.path.dirname(__file__), '..', 'backend', 'static', 'audio_effects.js'), encoding='utf-8') as f:
            audio_js = f.read()
        self.assertIn('dreams.mp3', audio_js)
        self.assertIn('unlockMobileAudio', audio_js)
        self.assertIn('audio_autoplay_blocked', audio_js)

        # Verify sockets.py broadcasts track_title Dreams 🎵
        with open(os.path.join(os.path.dirname(__file__), '..', 'backend', 'sockets.py'), encoding='utf-8') as f:
            sockets_py = f.read()
        self.assertIn("dream", sockets_py)
        self.assertIn("Dreams 🎵", sockets_py)

        # Verify display.html has Dreams and mobile unlock banner
        with open(os.path.join(os.path.dirname(__file__), '..', 'backend', 'templates', 'display.html'), encoding='utf-8') as f:
            display_html = f.read()
        self.assertIn("Dreams 🎵", display_html)
        self.assertIn("stageAudioUnlockBanner", display_html)
        self.assertIn("unlockMobileStageAudio", display_html)

        # Verify audio serving routes for dreams
        res_static = self.client.get('/static/audio/dreams.mp3')
        self.assertEqual(res_static.status_code, 200)

        res_audio = self.client.get('/audio/dreams.mp3')
        self.assertEqual(res_audio.status_code, 200)

        res_audio_cap = self.client.get('/audio/Dreams.mp3')
        self.assertEqual(res_audio_cap.status_code, 200)


if __name__ == '__main__':
    unittest.main()
