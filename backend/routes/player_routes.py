from flask import Blueprint, render_template, request, redirect, url_for, jsonify
from ..models import Game, Player
from .. import db
import random

player_bp = Blueprint('player', __name__, url_prefix='/player')


def init_default_game():
    if not Game.query.first():
        game = Game(
            language='ar',
            quote="القطة البيضاء تلعب بالخيط",
            target_word="قطة",
            scrambled_letters=''.join(random.sample("قطة", len("قطة")))
        )
        db.session.add(game)
        db.session.commit()


@player_bp.route('/register', methods=['GET', 'POST'])
def register():
    init_default_game()

    if request.method == 'POST':
        name = request.form.get('name')
        if name:
            game = Game.query.first()
            player = Player(name=name, game_id=game.id)
            db.session.add(player)
            db.session.commit()
            return redirect(url_for('player.play', player_id=player.id))

    return render_template('player/register.html')


@player_bp.route('/play/<int:player_id>')
def play(player_id):
    player = Player.query.get_or_404(player_id)
    game = Game.query.get_or_404(player.game_id)
    return render_template('player/play.html',
                           player=player,
                           game=game,
                           letters=game.scrambled_letters)