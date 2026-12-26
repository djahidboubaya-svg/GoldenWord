from flask import request, session
from flask_socketio import emit, join_room, leave_room
from datetime import datetime
try:
    from datetime import UTC
except ImportError:
    from datetime import timezone
    UTC = timezone.utc

from . import db, storage
from .models import Room, Player, Answer
from .game_logic import (
    calculate_word_price, scramble_word, get_letter_images, get_letter_order,
    normalize_arabic_text, check_letters_match
)


def register_socket_events(socketio):
    """تسجيل جميع أحداث SocketIO التفاعلية للمسابقات المباشرة"""

    @socketio.on('connect')
    def handle_connect():
        emit('connection_status', {'status': 'connected', 'sid': request.sid})

    @socketio.on('disconnect')
    def handle_disconnect():
        pass

    @socketio.on('join_game_room')
    def handle_join_game_room(data):
        """انضمام عميل (شاشة، مقدم، أو متسابق) إلى غرفة المسابقة"""
        room_code = str(data.get('room_code', '')).strip().upper()
        role = data.get('role', 'player')  # player, host, display, gallery
        player_name = data.get('player_name', '').strip()

        if not room_code or room_code in ('GLOBAL', 'عام'):
            if role in ('display', 'projector', 'host', 'teacher', 'gallery', 'dashboard', 'institution'):
                join_room('global_projector_channel')
                emit('room_joined_success', {'room_code': 'GLOBAL', 'role': role})
                return
            emit('error', {'message': 'رمز الغرفة مطلوب'})
            return

        join_room(room_code)
        if role in ('display', 'projector', 'host', 'teacher', 'gallery', 'dashboard', 'institution'):
            join_room('global_projector_channel')

        # إذا كان المنضم لاعباً، نسجله في قاعدة البيانات ونبلغ شاشة العرض ولوحة التحكم
        if role == 'player' and player_name:
            try:
                room = Room.query.filter_by(room_code=room_code).first()
                if not room:
                    room = Room(room_code=room_code, room_name=f"مسابقة {room_code}", language='ar')
                    db.session.add(room)
                    db.session.commit()
                player = Player.query.filter(
                    (Player.name == player_name) & 
                    ((Player.game_id == room.id) | (Player.game_id.is_(None)))
                ).first()
                if not player:
                    player = Player(name=player_name, game_id=room.id)
                    db.session.add(player)
                elif player.game_id != room.id:
                    player.game_id = room.id
                db.session.commit()
            except Exception as e:
                db.session.rollback()
                print(f"⚠️ [Socket Join Player DB Error] {e}", flush=True)

            emit('player_joined', {
                'player_name': player_name,
                'room_code': room_code,
                'joined_at': datetime.now(UTC).isoformat()
            }, to=room_code)

        emit('room_joined_success', {
            'room_code': room_code,
            'role': role
        })

    @socketio.on('leave_game_room')
    def handle_leave_game_room(data):
        room_code = str(data.get('room_code', '')).strip().upper()
        player_name = data.get('player_name', '').strip()
        if room_code:
            leave_room(room_code)
            if player_name:
                emit('player_left', {'player_name': player_name, 'room_code': room_code}, to=room_code)

    @socketio.on('host_start_round')
    def handle_host_start_round(data):
        """المقدم يبدأ جولة جديدة: تعميم الكلمة والحروف والوقت على كل الشاشات"""
        room_code = str(data.get('room_code', '')).strip().upper()
        if not room_code:
            return

        room = Room.query.filter_by(room_code=room_code).first()
        if not room:
            emit('error', {'message': 'الغرفة غير موجودة'})
            return

        duration = data.get('duration', 60)
        round_number = data.get('round_number', 1)

        # تحديث بيانات الغرفة إذا أُرسلت كلمة جديدة
        if 'target_word' in data and data['target_word']:
            room.target_word = data['target_word']
            room.scrambled_letters = scramble_word(data['target_word'], room.language)
            room.letter_order = get_letter_order(room.scrambled_letters, room.language)
            db.session.commit()

        # إرسال حدث بدء الجولة لكافة المتصلين في الغرفة
        emit('round_started', {
            'room_code': room_code,
            'round_number': round_number,
            'duration': duration,
            'quote': room.quote,
            'scrambled_letters': room.scrambled_letters,
            'letter_images': get_letter_images(room.scrambled_letters, room.language),
            'letter_order': room.letter_order or {},
            'language': room.language,
            'started_at': datetime.now(UTC).isoformat()
        }, to=room_code)

    @socketio.on('host_timer_control')
    def handle_timer_control(data):
        """التحكم بالموقت (إيقاف مؤقت، استئناف، إنهاء)"""
        room_code = str(data.get('room_code', '')).strip().upper()
        action = data.get('action')  # pause, resume, reset, stop
        seconds_left = data.get('seconds_left', 0)

        if room_code and action:
            emit('timer_updated', {
                'action': action,
                'seconds_left': seconds_left,
                'room_code': room_code
            }, to=room_code)

    @socketio.on('player_submit_answer')
    def handle_player_submit_answer(data):
        """استقبال إجابة لاعب عبر SocketIO وحفظها وتعميمها على شاشة التحكم والمعرض"""
        room_code = str(data.get('room_code', '')).strip().upper()
        player_name = str(data.get('player_name', '')).strip()
        submitted_word = str(data.get('submitted_word', '')).strip()

        raw_price = data.get('suggested_price')
        if raw_price is None:
            raw_price = data.get('price', 0)
        suggested_price = 0
        if raw_price is not None:
            try:
                if isinstance(raw_price, str):
                    arabic_digits = "٠١٢٣٤٥٦٧٨٩"
                    for i, d in enumerate(arabic_digits):
                        raw_price = raw_price.replace(d, str(i))
                    clean_digits = ''.join(c for c in raw_price if c.isdigit() or c == '-')
                    suggested_price = int(clean_digits) if clean_digits else 0
                elif isinstance(raw_price, (int, float)):
                    suggested_price = int(raw_price)
            except Exception:
                suggested_price = 0

        if not room_code or not player_name or not submitted_word:
            emit('error', {'message': 'بيانات الإجابة غير مكتملة'})
            return

        answer_id = None
        calculated_price = 0
        answer = None
        try:
            room = Room.query.filter_by(room_code=room_code).first()
            if not room:
                room = Room(room_code=room_code, room_name=f"مسابقة {room_code}", language='ar')
                db.session.add(room)
                db.session.commit()

            # البحث عن اللاعب أو إنشائه بأمان كامل
            player = Player.query.filter(
                (Player.name == player_name) & 
                ((Player.game_id == room.id) | (Player.game_id.is_(None)))
            ).first()
            if not player:
                player = Player(name=player_name, game_id=room.id)
                db.session.add(player)
                db.session.commit()
            elif player.game_id != room.id:
                player.game_id = room.id
                db.session.commit()

            # حساب السعر البرمجي
            calculated_price = calculate_word_price(submitted_word, room.language)
            scrambled = room.scrambled_letters or scramble_word(submitted_word, room.language) or submitted_word
            is_valid_chars = check_letters_match(submitted_word, scrambled, room.language)
            is_price_correct = (calculated_price == suggested_price)
            score = calculated_price if is_valid_chars and is_price_correct else 0

            # البحث عن إجابة سابقة لنفس اللاعب في هذه الغرفة
            answer = Answer.query.filter(
                (Answer.player_id == player.id) &
                ((Answer.game_id == room.id) | (Answer.room_code == room_code))
            ).order_by(Answer.id.desc()).first()

            if not answer:
                answer = Answer(
                    player_id=player.id,
                    game_id=room.id,
                    room_code=room_code,
                    submitted_word=submitted_word,
                    suggested_price=suggested_price,
                    calculated_price=calculated_price,
                    final_score=score,
                    is_valid=is_valid_chars,
                    uses_valid_letters=is_valid_chars,
                    is_price_correct=is_price_correct,
                    language=room.language,
                    scrambled_letters=scrambled
                )
                db.session.add(answer)
            else:
                answer.game_id = room.id
                answer.room_code = room_code
                answer.submitted_word = submitted_word
                answer.suggested_price = suggested_price
                answer.calculated_price = calculated_price
                answer.is_valid = is_valid_chars
                answer.uses_valid_letters = is_valid_chars
                answer.is_price_correct = is_price_correct
                answer.final_score = score
                if not answer.scrambled_letters:
                    answer.scrambled_letters = scrambled

            db.session.commit()
            answer_id = answer.id
            try:
                storage.upsert_answer(answer.to_dict())
                storage.upsert_player(player.to_dict())
            except Exception as st_err:
                print(f"⚠️ [JSON storage socket submit warning]: {st_err}", flush=True)
            print(f"💾 [Socket حفظ الإجابة] تم حفظ إجابة {player_name}: '{submitted_word}' (غرفة: {room_code}, معرّف: {answer_id})", flush=True)
        except Exception as e:
            db.session.rollback()
            print(f"⚠️ [Socket خطأ حفظ الإجابة] {e}", flush=True)

        is_speed_bonus = bool(data.get('is_speed_bonus', False))

        if answer_id is not None:
            # إشعار المتسابق بأن الإجابة وصلت بنجاح وحُفظت بقاعدة البيانات
            emit('submission_confirmed', {
                'success': True,
                'answer_id': answer_id,
                'submitted_word': submitted_word,
                'calculated_price': calculated_price,
                'is_speed_bonus': is_speed_bonus
            })

            # إشعار شاشات المقدم والمعرض باستلام إجابة جديدة
            emit('new_answer_received', {
                'player_name': player_name,
                'submitted_word': submitted_word,
                'suggested_price': suggested_price,
                'calculated_price': calculated_price,
                'room_code': room_code,
                'answer_id': answer_id,
                'is_speed_bonus': is_speed_bonus,
                'created_at': datetime.now(UTC).isoformat()
            }, to=room_code)
        else:
            emit('submission_confirmed', {
                'success': False,
                'message': 'تعذر حفظ الإجابة في قاعدة البيانات'
            })

    @socketio.on('host_evaluate_answer')
    def handle_host_evaluate_answer(data):
        """تقييم إجابة لاعب وحفظها بقاعدة البيانات وتحديث النتيجة لحظياً على شاشات العرض"""
        room_code = str(data.get('room_code', '')).strip().upper()
        player_name = str(data.get('player_name', '')).strip()
        final_score = int(data.get('final_score') or data.get('score') or 0)
        raw_decision = str(data.get('word_decision') or data.get('decision') or 'accepted').lower()
        word_decision = 'accepted' if raw_decision in ['accept', 'accepted'] else 'rejected'
        suggested_price = int(data.get('suggested_price') or data.get('price') or 0)
        calculated_price = int(data.get('calculated_price') or 0)
        raw_price_correct = data.get('price_correct') if 'price_correct' in data else data.get('is_price_correct')
        if raw_price_correct is not None:
            price_correct = bool(raw_price_correct)
        else:
            price_correct = (suggested_price > 0 and calculated_price > 0 and suggested_price == calculated_price)
        submitted_word = str(data.get('submitted_word', '')).strip()

        # حفظ نتيجة التقييم مباشرة في قاعدة البيانات
        try:
            room = Room.query.filter_by(room_code=room_code).first()
            if not room:
                room = Room(room_code=room_code, room_name=f"غرفة {room_code}", language='ar')
                db.session.add(room)
                db.session.commit()

            player = Player.query.filter(
                (Player.name == player_name) & 
                ((Player.game_id == room.id) | (Player.game_id.is_(None)))
            ).first()
            if not player:
                player = Player(name=player_name, game_id=room.id)
                db.session.add(player)
                db.session.commit()

            answer = None
            if player:
                answer = Answer.query.filter(
                    (Answer.player_id == player.id) &
                    ((Answer.game_id == room.id) | (Answer.room_code == room.room_code))
                ).order_by(Answer.id.desc()).first()

            if not answer and submitted_word:
                calc_p = calculate_word_price(submitted_word, room.language)
                answer = Answer(
                    player_id=player.id,
                    game_id=room.id,
                    room_code=room.room_code,
                    submitted_word=submitted_word,
                    suggested_price=suggested_price,
                    calculated_price=calc_p,
                    final_score=final_score,
                    is_word_accepted=(word_decision == 'accepted'),
                    is_price_correct=price_correct,
                    is_valid=(word_decision == 'accepted'),
                    uses_valid_letters=price_correct,
                    language=room.language,
                    scrambled_letters=room.scrambled_letters or scramble_word(submitted_word) or submitted_word
                )
                db.session.add(answer)
            elif answer:
                answer.final_score = final_score
                answer.is_word_accepted = (word_decision == 'accepted')
                answer.is_price_correct = price_correct
                answer.is_valid = (word_decision == 'accepted')
                answer.uses_valid_letters = price_correct
                answer.game_id = room.id
                answer.room_code = room.room_code
                if submitted_word:
                    answer.submitted_word = submitted_word

            db.session.commit()
            try:
                if answer:
                    storage.upsert_answer(answer.to_dict())
            except Exception as st_err:
                print(f"⚠️ [JSON storage socket eval warning]: {st_err}", flush=True)
            print(f"💾 [Socket حفظ التقييم] تم حفظ نتيجة {player_name}: {final_score} نقطة (قرار: {word_decision})", flush=True)
        except Exception as e:
            db.session.rollback()
            print(f"⚠️ [Socket خطأ حفظ التقييم] {e}", flush=True)

        eval_payload = {
            'player_name': player_name,
            'final_score': final_score,
            'score': final_score,
            'word_decision': word_decision,
            'is_word_accepted': (word_decision == 'accepted'),
            'price_correct': price_correct,
            'is_price_correct': price_correct,
            'submitted_word': submitted_word or (answer.submitted_word if answer else ''),
            'suggested_price': suggested_price or (answer.suggested_price if answer else 0),
            'calculated_price': calculated_price or (answer.calculated_price if answer else 0),
            'room_code': room_code,
            'answer_id': answer.id if answer else None,
            'evaluated_at': datetime.now(UTC).isoformat()
        }

        emit('answer_evaluated', eval_payload, to=room_code)
        emit('answer_evaluated', eval_payload, to='global_projector_channel')
        socketio.emit('answer_evaluated', eval_payload, to=room_code)
        socketio.emit('answer_evaluated', eval_payload)
        print(f"📡 [Socket بث التقييم] تم إرسال تقييم {player_name} ({final_score} نقطة) لهاتفه ولكافة شاشات الغرفة {room_code}", flush=True)

    @socketio.on('host_reveal_word')
    def handle_reveal_word(data):
        """كشف الكلمة المستهدفة للشاشات الكبيرة وللمتسابقين"""
        room_code = str(data.get('room_code', '')).strip().upper()
        room = Room.query.filter_by(room_code=room_code).first()
        target_word = room.target_word if room else data.get('target_word', '')
        calculated_price = calculate_word_price(target_word, room.language if room else 'ar')

        emit('target_word_revealed', {
            'target_word': target_word,
            'calculated_price': calculated_price,
            'room_code': room_code
        }, to=room_code)

    @socketio.on('host_announce_winners')
    def handle_announce_winners(data):
        """إعلان الفائزين وحفظهم في قاعدة البيانات وإطلاق الاحتفالات في جميع الشاشات"""
        room_code = str(data.get('room_code', '')).strip().upper()
        winners = data.get('winners', [])

        # حفظ وتثبيت حالة الفوز والترتيب في قاعدة البيانات
        try:
            room = Room.query.filter_by(room_code=room_code).first()
            if room:
                answers = Answer.query.filter(
                    (Answer.game_id == room.id) | (Answer.room_code == room.room_code)
                ).all()

                if answers:
                    for a in answers:
                        a.is_winner = False
                        a.player_rank = None
                        if not a.game_id:
                            a.game_id = room.id
                        if not a.room_code:
                            a.room_code = room.room_code

                    sorted_answers = sorted(answers, key=lambda x: x.final_score or 0, reverse=True)
                    highest_score = sorted_answers[0].final_score or 0

                    winner_names = set()
                    w_single = data.get('winner')
                    if w_single:
                        if isinstance(w_single, dict) and 'player_name' in w_single:
                            winner_names.add(w_single['player_name'])
                        elif isinstance(w_single, str):
                            winner_names.add(w_single)
                    if winners and isinstance(winners, list):
                        for w in winners:
                            if isinstance(w, dict) and 'player_name' in w:
                                winner_names.add(w['player_name'])
                            elif isinstance(w, str):
                                winner_names.add(w)

                    rankings = []
                    calculated_winners = []
                    for rank, a in enumerate(sorted_answers, start=1):
                        a.player_rank = rank
                        p_name = a.player.name if a.player else ''
                        is_win = (highest_score > 0 and a.final_score == highest_score) or (p_name in winner_names)
                        a.is_winner = is_win
                        item_data = {
                            'player_name': p_name,
                            'rank': rank,
                            'player_rank': rank,
                            'final_score': a.final_score or 0,
                            'score': a.final_score or 0,
                            'submitted_word': a.submitted_word or '',
                            'suggested_price': a.suggested_price or 0,
                            'calculated_price': a.calculated_price or 0,
                            'is_winner': is_win
                        }
                        rankings.append(item_data)
                        if is_win:
                            calculated_winners.append(item_data)

                    if calculated_winners and not winners:
                        winners = calculated_winners

                    db.session.commit()
                    if db.engine.dialect.name != 'postgresql':
                        try:
                            storage.sync_db_to_json(db.session, {'Answer': Answer})
                        except Exception as st_err:
                            print(f"⚠️ [JSON storage socket winners warning]: {st_err}", flush=True)
                    print(f"👑 [Socket حفظ الفائزين] تم تثبيت نتائج وفائزي الغرفة {room_code} في قاعدة البيانات", flush=True)
        except Exception as e:
            db.session.rollback()
            print(f"⚠️ [Socket خطأ حفظ الفائزين] {e}", flush=True)

        top_winner = None
        if winners and len(winners) > 0:
            top_winner = winners[0]
        elif rankings and len(rankings) > 0:
            top_winner = rankings[0]

        win_payload = {
            'room_code': room_code,
            'winners': winners,
            'winner': top_winner,
            'rankings': rankings if 'rankings' in locals() and rankings else winners,
            'highest_score': highest_score if 'highest_score' in locals() else (top_winner.get('final_score', 0) if isinstance(top_winner, dict) else 0),
            'total_players': len(rankings) if 'rankings' in locals() and rankings else len(winners),
            'announced_at': datetime.now(UTC).isoformat()
        }

        emit('winners_announced', win_payload, to=room_code)
        emit('winners_announced', win_payload, to='global_projector_channel')
        socketio.emit('winners_announced', win_payload, to=room_code)
        socketio.emit('winners_announced', win_payload)
        print(f"👑 [Socket بث الفائزين] تم إرسال إعلان الفوز والترتيب لكافة هواتف المتسابقين في الغرفة {room_code}", flush=True)

    # حالة ملء الشاشة للمسلاط على مستوى الخادم
    _stage_fs_active = [False]

    def is_window_fullscreen(hwnd, user32):
        """التحقق الدقيق من كون نافذة المتصفح في وضع ملء الشاشة الكامل على مستوى نظام ويندوز"""
        try:
            from ctypes import wintypes
            user32.MonitorFromWindow.restype = wintypes.HMONITOR
            user32.MonitorFromWindow.argtypes = [wintypes.HWND, wintypes.DWORD]

            class MONITORINFO(ctypes.Structure):
                _fields_ = [
                    ('cbSize', wintypes.DWORD),
                    ('rcMonitor', wintypes.RECT),
                    ('rcWork', wintypes.RECT),
                    ('dwFlags', wintypes.DWORD)
                ]

            user32.GetMonitorInfoW.restype = wintypes.BOOL
            user32.GetMonitorInfoW.argtypes = [wintypes.HMONITOR, ctypes.POINTER(MONITORINFO)]

            rect = wintypes.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(rect))
            hMon = user32.MonitorFromWindow(hwnd, 2)  # MONITOR_DEFAULTTONEAREST
            mi = MONITORINFO()
            mi.cbSize = ctypes.sizeof(MONITORINFO)
            user32.GetMonitorInfoW(hMon, ctypes.byref(mi))

            # النافذة تغطي أبعاد الشاشة بالكامل (بدون شريط مهام أو أشرطة متصفح)
            return (rect.left <= mi.rcMonitor.left and 
                    rect.top <= mi.rcMonitor.top and 
                    rect.right >= mi.rcMonitor.right and 
                    rect.bottom >= mi.rcMonitor.bottom)
        except Exception:
            return False

    def trigger_windows_fullscreen(action='toggle'):
        """التحكم المباشر في ملء الشاشة للمسلاط عبر نظام ويندوز (F11) لضمان العمل التام وتجاوز قيود المتصفحات"""
        if sys.platform != 'win32':
            return
        try:
            import ctypes
            from ctypes import wintypes
            user32 = ctypes.windll.user32
            kernel32 = ctypes.windll.kernel32

            # ربط الثريد بسطح مكتب الإدخال التفاعلي (المسلاط والشاشات النشطة)
            hInputDesk = user32.OpenInputDesktop(0, False, 0x01FF)
            if hInputDesk:
                user32.SetThreadDesktop(hInputDesk)

            VK_F11 = 0x7A
            VK_MENU = 0x12  # Alt key
            KEYEVENTF_KEYUP = 0x0002

            # البحث عن نافذة المتصفح التي تعرض اللعبة والمسلاط مع منح الأولوية لشاشات العرض المباشرة
            high_priority_hwnds = []
            browser_hwnds = []

            def enum_cb(hwnd, lparam):
                if user32.IsWindowVisible(hwnd):
                    length = user32.GetWindowTextLengthW(hwnd)
                    if length > 0:
                        buff = ctypes.create_unicode_buffer(length + 1)
                        user32.GetWindowTextW(hwnd, buff, length + 1)
                        title = buff.value
                        tl = title.lower()

                        # استبعاد نوافذ الريموت أو لوحة التحكم أو برامج التطوير
                        if any(ex in tl for ex in ['ريموت', 'remote', 'control_panel', 'لوحة التحكم', 'antigravity', 'visual studio', 'code', 'powershell', 'cmd']):
                            return True

                        # نوافذ العرض المباشر للمسلاط
                        if any(w in tl for w in ['شاشة المسرح', 'عرض المباشر', 'display', 'عجلة اختيار رؤساء', 'صالة المتسابقين', 'goldenword', 'render']):
                            high_priority_hwnds.append((hwnd, title))
                        elif any(w in tl for w in ['الكلمة الذهبية']):
                            high_priority_hwnds.append((hwnd, title))
                        elif any(w in tl for w in ['chrome', 'edge', 'firefox', 'brave', 'opera']):
                            browser_hwnds.append((hwnd, title))
                return True

            PROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
            if hInputDesk:
                user32.EnumDesktopWindows(hInputDesk, PROC(enum_cb), 0)
            else:
                user32.EnumWindows.argtypes = [PROC, wintypes.LPARAM]
                user32.EnumWindows.restype = wintypes.BOOL
                user32.EnumWindows(PROC(enum_cb), 0)

            target_tuple = (high_priority_hwnds[0] if high_priority_hwnds else 
                            (browser_hwnds[0] if browser_hwnds else None))
            target = target_tuple[0] if target_tuple else user32.GetForegroundWindow()

            if not target:
                print("⚠️ [ويندوز F11] لم يتم العثور على نافذة مناسبة للمسلاط", flush=True)
                return

            currently_fs = is_window_fullscreen(target, user32)

            need_f11 = False
            if action in ('enter', 'fullscreen_enter'):
                if not currently_fs:
                    need_f11 = True
            elif action in ('exit', 'fullscreen_exit'):
                if currently_fs:
                    need_f11 = True
            else:  # toggle
                need_f11 = True

            if need_f11:
                # رفع نافذة العرض للمقدمة باستخدام AttachThreadInput وحيلة مفتاح Alt
                fg = user32.GetForegroundWindow()
                fg_thread = user32.GetWindowThreadProcessId(fg, None)
                cur_thread = kernel32.GetCurrentThreadId()

                if fg_thread and fg_thread != cur_thread:
                    user32.AttachThreadInput(cur_thread, fg_thread, True)

                user32.keybd_event(VK_MENU, 0x38, 0, 0)
                user32.ShowWindow(target, 3)  # SW_MAXIMIZE
                user32.SetForegroundWindow(target)
                user32.SetFocus(target)
                user32.keybd_event(VK_MENU, 0x38, KEYEVENTF_KEYUP, 0)

                if fg_thread and fg_thread != cur_thread:
                    user32.AttachThreadInput(cur_thread, fg_thread, False)

                time.sleep(0.08)

                # إرسال مفتاح F11 إلى نظام ويندوز مع Scan Code لضمان قبوله من كروم
                scan_code = user32.MapVirtualKeyW(VK_F11, 0) or 0x57
                user32.keybd_event(VK_F11, scan_code, 0, 0)
                time.sleep(0.06)
                user32.keybd_event(VK_F11, scan_code, KEYEVENTF_KEYUP, 0)

                new_fs_state = (action == 'enter') if action in ('enter', 'exit') else (not currently_fs)
                _stage_fs_active[0] = new_fs_state
                socketio.emit('stage_fullscreen_status', {'is_fullscreen': new_fs_state, 'timestamp': datetime.now(UTC).isoformat()})
                print(f"🖥️ [ويندوز F11] تم إرسال ضغطة ملء الشاشة للمسلاط بنجاح (الإجراء: {action}، نافذة: {target} - {target_tuple[1] if target_tuple else ''})", flush=True)
            else:
                new_fs_state = (action == 'enter')
                _stage_fs_active[0] = new_fs_state
                socketio.emit('stage_fullscreen_status', {'is_fullscreen': new_fs_state, 'timestamp': datetime.now(UTC).isoformat()})
                print(f"🖥️ [ويندوز F11] نافذة المسلاط ({target}) في الحالة المطلوبة بالفعل (ممتلئة: {currently_fs})", flush=True)

        except Exception as e:
            print(f"⚠️ [ويندوز F11 خطأ] {e}", flush=True)

    @socketio.on('host_display_control')
    def handle_host_display_control(data):
        """تحكم ريموت الأستاذ بما يعرض على شاشة المسرح والمسلاط Data Show ولوحة المؤسسة مع ضمان البث الكامل"""
        room_code = str(data.get('room_code', '')).strip().upper()
        command = str(data.get('command') or data.get('action', '')).strip()
        payload = data.get('payload', {})

        if not command:
            return

        msg = {
            'command': command,
            'payload': payload,
            'room_code': room_code,
            'timestamp': datetime.now(UTC).isoformat()
        }

        print(f"📡 [ريموت الأستاذ] استلام أمر تحكم بالمسلاط واللوحة: {command} | غرفة: {room_code} | تفاصيل: {payload}", flush=True)

        # التحكم بنظام التشغيل لملء الشاشة فورياً
        if command in ('enter_fullscreen', 'fullscreen_enter'):
            trigger_windows_fullscreen('enter')
        elif command in ('exit_fullscreen', 'fullscreen_exit'):
            trigger_windows_fullscreen('exit')
        elif command in ('toggle_fullscreen', 'toggle_fs'):
            action = payload.get('state', 'toggle')
            trigger_windows_fullscreen(action)

        # بث مركزي وموحد لجميع شاشات العرض ولوحات التحكم المتصلة (مرة واحدة فقط لمنع التكرار والفوضى الصوتية)
        socketio.emit('display_control_command', msg)
        socketio.emit('dashboard_control_command', msg)

        # 5. بث وتتبع حالة الموسيقى للمسلاط ولكافة الريموتات المتصلة لضمان التزامن الكامل
        if command in ('start_music', 'play_music'):
            track = str(payload.get('track', 'goldenword')).strip()
            if 'algeria' in track.lower():
                title = 'Algeria 🇩🇿'
            elif 'primot' in track.lower():
                title = 'موسيقى التشويق (Primot)'
            elif 'dream' in track.lower():
                title = 'Dreams 🎵'
            else:
                title = 'شارة الكلمة الذهبية'
            music_status = {
                'is_playing': True,
                'track': track,
                'track_title': title,
                'timestamp': datetime.now(UTC).isoformat()
            }
            socketio.emit('stage_music_status', music_status)
        elif command in ('stop_music', 'music_stop'):
            music_status = {
                'is_playing': False,
                'track': None,
                'track_title': '',
                'fade_out': True,
                'timestamp': datetime.now(UTC).isoformat()
            }
            socketio.emit('stage_music_status', music_status)

        # إذا كان الأمر إعلان الفائزين، نقوم باسترجاع وبث نتائج الفائزين لهواتف المتسابقين فورياً
        if command in ('announce_winners', 'dashboard_announce_winners', 'gallery_declare_final_winner'):
            try:
                target_code = room_code if (room_code and room_code != 'GLOBAL') else ''
                if not target_code and isinstance(payload, dict):
                    target_code = str(payload.get('room_code', '')).strip().upper()
                if target_code:
                    room = Room.query.filter_by(room_code=target_code).first()
                    if room:
                        answers = Answer.query.filter(
                            (Answer.game_id == room.id) | (Answer.room_code == room.room_code)
                        ).order_by(Answer.final_score.desc()).all()
                        if answers:
                            sorted_answers = sorted(answers, key=lambda x: x.final_score or 0, reverse=True)
                            highest_score = sorted_answers[0].final_score or 0
                            winners = []
                            rankings = []
                            for r_idx, a in enumerate(sorted_answers, start=1):
                                p_name = a.player.name if a.player else 'غير معروف'
                                is_win = (highest_score > 0 and a.final_score == highest_score) or a.is_winner
                                item = {
                                    'player_name': p_name,
                                    'rank': a.player_rank or r_idx,
                                    'player_rank': a.player_rank or r_idx,
                                    'final_score': a.final_score or 0,
                                    'score': a.final_score or 0,
                                    'submitted_word': a.submitted_word or '',
                                    'suggested_price': a.suggested_price or 0,
                                    'calculated_price': a.calculated_price or 0,
                                    'is_winner': bool(is_win)
                                }
                                rankings.append(item)
                                if is_win:
                                    winners.append(item)

                            top_w = winners[0] if winners else (rankings[0] if rankings else None)
                            w_payload = {
                                'room_code': target_code,
                                'winners': winners,
                                'winner': top_w,
                                'rankings': rankings,
                                'highest_score': highest_score,
                                'total_players': len(rankings),
                                'announced_at': datetime.now(UTC).isoformat()
                            }
                            socketio.emit('winners_announced', w_payload, to=target_code)
                            socketio.emit('winners_announced', w_payload, to='global_projector_channel')
                            socketio.emit('winners_announced', w_payload)
            except Exception as e_cmd_w:
                print(f"⚠️ [Display Control Winner Broadcast Warning]: {e_cmd_w}", flush=True)

    @socketio.on('stage_fullscreen_changed')
    def handle_stage_fullscreen_changed(data):
        """مزامنة حالة ملء الشاشة للمسلاط مع ريموت الأستاذ ولكافة شاشات التحكم"""
        room_code = str(data.get('room_code', '')).strip().upper()
        is_fullscreen = bool(data.get('is_fullscreen', False))
        _stage_fs_active[0] = is_fullscreen
        msg = {
            'is_fullscreen': is_fullscreen,
            'room_code': room_code,
            'timestamp': datetime.now(UTC).isoformat()
        }
        socketio.emit('stage_fullscreen_status', msg)

    @socketio.on('host_dashboard_control')
    def handle_host_dashboard_control(data):
        """تحكم ريموت الأستاذ المباشر في لوحة قيادة المسابقة الخاصة بالمؤسسة"""
        room_code = str(data.get('room_code', '')).strip().upper()
        command = str(data.get('command') or data.get('action', '')).strip()
        payload = data.get('payload', {})

        if not command:
            return

        msg = {
            'command': command,
            'payload': payload,
            'room_code': room_code,
            'timestamp': datetime.now(UTC).isoformat()
        }

        print(f"🏛️ [ريموت الأستاذ] أمر تسيير لوحة المؤسسة: {command} | غرفة: {room_code}", flush=True)

        # بث مركزي وموحد لجميع شاشات العرض واللوحات المتصلة (مرة واحدة فقط لمنع التكرار)
        socketio.emit('dashboard_control_command', msg)
        socketio.emit('display_control_command', msg)


