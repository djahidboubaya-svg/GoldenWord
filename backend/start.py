from backend import create_app, db
from backend.routes import player_routes, admin_routes

app = create_app()

# Enregistrement des routes
app.register_blueprint(player_routes.player_bp, url_prefix='/api/player')
app.register_blueprint(admin_routes.admin_bp, url_prefix='/api/admin')

@app.route('/')
def home():
    return "مرحباً بك في نظام إدارة اللعبة!"

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
