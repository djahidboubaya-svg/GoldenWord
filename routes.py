from flask import Blueprint, jsonify, request, render_template
from datetime import datetime
import platform
from backend.models import Quote, Room, Player, Answer, db  # المسار الصحيح للنماذج

api_blueprint = Blueprint('api', __name__, url_prefix='/api')


@api_blueprint.route('/health', methods=['GET'])
def health_check():
    """Comprehensive health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Game TV Show API",
        "version": "2.0.1",
        "timestamp": datetime.utcnow().isoformat(),
        "system": {
            "python_version": platform.python_version(),
            "platform": platform.platform()
        },
        "endpoints": {
            "test": "/api/test",
            "status": "/api/status"
        }
    })


@api_blueprint.route('/test', methods=['GET'])
def test_endpoint():
    """Enhanced test endpoint with more details"""
    return jsonify({
        "success": True,
        "message": "API connection established successfully",
        "response_time": datetime.utcnow().isoformat(),
        "data": {
            "service": "Game TV Show Backend",
            "features": [
                "User authentication",
                "Game management",
                "Real-time updates"
            ]
        },
        "metadata": {
            "version": "2.0.1",
            "environment": "development"
        }
    })


@api_blueprint.route('/status', methods=['GET'])
def system_status():
    """System status and diagnostics endpoint"""
    return jsonify({
        "status": "operational",
        "components": {
            "database": "connected",
            "cache": "enabled",
            "authentication": "active"
        },
        "uptime": "00:05:23:45"  # Example format: DD:HH:MM:SS
    })


# Routes جديدة لإدارة قاعدة البيانات
@api_blueprint.route('/quotes', methods=['GET'])
def get_quotes():
    """Get all quotes"""
    try:
        quotes = Quote.query.all()
        return jsonify([{
            'id': q.id,
            'text': q.text,
            'language': q.language,
            'category': q.category,
            'is_active': q.is_active,
            'author': getattr(q, 'author', ''),
            'age_group': getattr(q, 'age_group', '')
        } for q in quotes])
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_blueprint.route('/rooms', methods=['GET'])
def get_rooms():
    """Get all rooms"""
    try:
        rooms = Room.query.all()
        return jsonify([{
            'id': r.id,
            'room_code': r.room_code,
            'room_name': r.room_name,
            'target_word': r.target_word,
            'language': r.language,
            'created_at': r.created_at.isoformat() if r.created_at else None
        } for r in rooms])
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_blueprint.route('/players', methods=['GET'])
def get_players():
    """Get all players"""
    try:
        players = Player.query.all()
        return jsonify([{
            'id': p.id,
            'name': p.name,
            'email': p.email,
            'game_id': p.game_id,
            'answers_count': len(p.answers) if p.answers else 0
        } for p in players])
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_blueprint.route('/answers', methods=['GET'])
def get_answers():
    """Get all answers"""
    try:
        answers = Answer.query.all()
        return jsonify([{
            'id': a.id,
            'player_name': a.player.name if a.player else 'غير معروف',
            'submitted_word': a.submitted_word,
            'suggested_price': a.suggested_price,
            'calculated_price': a.calculated_price,
            'final_score': a.final_score,
            'is_valid': a.is_valid,
            'room_code': a.room_code,
            'created_at': a.created_at.isoformat() if a.created_at else None
        } for a in answers])
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Routes للحذف
@api_blueprint.route('/quotes/<int:id>', methods=['DELETE'])
def delete_quote(id):
    """Delete a quote by ID"""
    try:
        quote = Quote.query.get_or_404(id)
        db.session.delete(quote)
        db.session.commit()
        return jsonify({'message': 'تم حذف المقولة بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@api_blueprint.route('/rooms/<int:id>', methods=['DELETE'])
def delete_room(id):
    """Delete a room by ID"""
    try:
        room = Room.query.get_or_404(id)
        db.session.delete(room)
        db.session.commit()
        return jsonify({'message': 'تم حذف الغرفة بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@api_blueprint.route('/players/<int:id>', methods=['DELETE'])
def delete_player(id):
    """Delete a player by ID"""
    try:
        player = Player.query.get_or_404(id)
        db.session.delete(player)
        db.session.commit()
        return jsonify({'message': 'تم حذف اللاعب بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@api_blueprint.route('/answers/<int:id>', methods=['DELETE'])
def delete_answer(id):
    """Delete an answer by ID"""
    try:
        answer = Answer.query.get_or_404(id)
        db.session.delete(answer)
        db.session.commit()
        return jsonify({'message': 'تم حذف الإجابة بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# Routes للتحديث
@api_blueprint.route('/quotes/<int:id>', methods=['PUT'])
def update_quote(id):
    """Update a quote by ID"""
    try:
        quote = Quote.query.get_or_404(id)
        data = request.get_json()

        if 'text' in data:
            quote.text = data['text']
        if 'language' in data:
            quote.language = data['language']
        if 'category' in data:
            quote.category = data['category']
        if 'is_active' in data:
            quote.is_active = data['is_active']
        if 'author' in data:
            quote.author = data['author']
        if 'age_group' in data:
            quote.age_group = data['age_group']

        db.session.commit()
        return jsonify({'message': 'تم تحديث المقولة بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# Route لإضافة مقولة جديدة
@api_blueprint.route('/quotes', methods=['POST'])
def add_quote():
    """Add a new quote"""
    try:
        data = request.get_json()

        new_quote = Quote(
            text=data['text'],
            language=data['language'],
            category=data['category'],
            is_active=data.get('is_active', True),
            author=data.get('author', ''),
            age_group=data.get('age_group', '')
        )

        db.session.add(new_quote)
        db.session.commit()

        return jsonify({
            'message': 'تم إضافة المقولة بنجاح',
            'id': new_quote.id
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# Route لعرض صفحة إدارة قاعدة البيانات
@api_blueprint.route('/admin-database')
def admin_database():
    """Admin database management page"""
    return render_template('admin-database.html')