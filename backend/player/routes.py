from flask import Blueprint, jsonify, request, render_template
from app import db  # استيراد مباشر
from models.payer import Player  # استيراد مباشر
from models.game import Game
from models.answer import Answer

player_bp = Blueprint('player', __name__,
                     template_folder='templates/player',
                     static_folder='static')

# ... (بقية الكود)

# ... بقية الكود بدون تغيير ...

ARABIC_LETTER_NAMES = {
    'أ': 'alif', 'ب': 'ba', 'ت': 'ta', 'ث': 'tha',
    'ج': 'jeem', 'ح': 'ha', 'خ': 'kha', 'د': 'dal',
    'ذ': 'dhal', 'ر': 'ra', 'ز': 'zay', 'س': 'seen',
    'ش': 'sheen', 'ص': 'sad', 'ض': 'dad', 'ط': 'ta',
    'ظ': 'dha', 'ع': 'ayn', 'غ': 'ghayn', 'ف': 'fa',
    'ق': 'qaf', 'к': 'kaf', 'ل': 'lam', 'м': 'meem',
    'ن': 'noon', 'ه': 'ha', 'و': 'waw', 'ي': 'ya'
}

@player_bp.route('/player')
def player_home():
    return render_template('player.html')

@player_bp.route('/api/player/join', methods=['POST'])
def join_game():
    data = request.json
    try:
        player = Player(name=data['player_name'], game_id=data['game_id'])
        db.session.add(player)
        db.session.commit()
        return jsonify({
            "status": "success",
            "player_id": player.id
        }), 200
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400

@player_bp.route('/api/player/answer', methods=['POST'])
def submit_answer():
    data = request.json
    try:
        answer = Answer(
            player_id=data['player_id'],
            game_id=data['game_id'],
            submitted_word=data['word'],
            calculated_price=data['price']
        )
        db.session.add(answer)
        db.session.commit()
        return jsonify({
            "status": "success",
            "answer_id": answer.id
        }), 200
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400