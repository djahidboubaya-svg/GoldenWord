from flask import request
from flask_socketio import emit, join_room, leave_room
from datetime import datetime
try:
    from datetime import UTC
except ImportError:
    from datetime import timezone
    UTC = timezone.utc

from . import db, storage
from .models import Room, Player, Answer
from .game_logic import calculate_word_price, scramble_word, get_letter_images, get_letter_order, normalize_arabic_text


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
            room.scrambled_letters = scramble_word(data['target_word'])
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
        suggested_price = int(data.get('suggested_price', 0))

        if not room_code or not player_name or not submitted_word:
            emit('error', {'message': 'بيانات الإجابة غير مكتملة'})
            return

        answer_id = None
        calculated_price = 0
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
            scrambled = room.scrambled_letters or scramble_word(submitted_word) or submitted_word
            is_valid_chars = all(c in scrambled for c in submitted_word if c != ' ') if scrambled else True
            is_price_correct = (calculated_price == suggested_price)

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
                    final_score=0,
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

        # إشعار المتسابق بأن الإجابة وصلت بنجاح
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
            'answer_id': answer.id,
            'is_speed_bonus': is_speed_bonus,
            'created_at': datetime.now(UTC).isoformat()
        }, to=room_code)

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

        emit('answer_evaluated', {
            'player_name': player_name,
            'final_score': final_score,
            'word_decision': word_decision,
            'price_correct': price_correct,
            'room_code': room_code
        }, to=room_code)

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

                    for rank, a in enumerate(sorted_answers, start=1):
                        a.player_rank = rank
                        p_name = a.player.name if a.player else ''
                        if (highest_score > 0 and a.final_score == highest_score) or (p_name in winner_names):
                            a.is_winner = True

                    db.session.commit()
                    try:
                        storage.sync_db_to_json(db.session, {'Answer': Answer})
                    except Exception as st_err:
                        print(f"⚠️ [JSON storage socket winners warning]: {st_err}", flush=True)
                    print(f"👑 [Socket حفظ الفائزين] تم تثبيت نتائج وفائزي الغرفة {room_code} في قاعدة البيانات", flush=True)
        except Exception as e:
            db.session.rollback()
            print(f"⚠️ [Socket خطأ حفظ الفائزين] {e}", flush=True)

        emit('winners_announced', {
            'room_code': room_code,
            'winners': winners,
            'announced_at': datetime.now(UTC).isoformat()
        }, to=room_code)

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

        # 1. إرسال إلى غرفة المسابقة المحددة
        if room_code and room_code != 'GLOBAL':
            emit('display_control_command', msg, to=room_code)
            emit('dashboard_control_command', msg, to=room_code)

        # 2. إرسال إلى القناة العامة للمسلاط لضمان وصول الأمر حتى لو كانت الشاشة بدون كود محدد
        emit('display_control_command', msg, to='global_projector_channel')
        emit('dashboard_control_command', msg, to='global_projector_channel')

        # 3. بث عام لجميع شاشات العرض ولوحات التحكم المتصلة بالخادم عبر emit
        emit('display_control_command', msg, broadcast=True)
        emit('dashboard_control_command', msg, broadcast=True)

        # 4. بث شامل ومباشر عبر socketio.emit لضمان وصول الأمر لكافة المتصفحات المفتوحة
        socketio.emit('display_control_command', msg)
        socketio.emit('dashboard_control_command', msg)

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

        if room_code and room_code != 'GLOBAL':
            emit('dashboard_control_command', msg, to=room_code)
            emit('display_control_command', msg, to=room_code)

        emit('dashboard_control_command', msg, to='global_projector_channel')
        emit('display_control_command', msg, to='global_projector_channel')

        emit('dashboard_control_command', msg, broadcast=True)
        emit('display_control_command', msg, broadcast=True)

        socketio.emit('dashboard_control_command', msg)
        socketio.emit('display_control_command', msg)


