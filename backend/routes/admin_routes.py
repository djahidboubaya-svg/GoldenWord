from flask import Blueprint, jsonify
from backend.models import Game, Player

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/games')
def get_games():
    games = Game.query.all()
    return jsonify([{'id': g.id, 'quote': g.quote} for g in games])

@admin_bp.route('/players')
def get_players():
    players = Player.query.all()
    return jsonify([{'id': p.id, 'name': p.name} for p in players])
