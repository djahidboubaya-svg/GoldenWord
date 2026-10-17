from backend import create_app
from backend.routes import player_routes, admin_routes

app = create_app()

# Enregistrement des blueprints
app.register_blueprint(player_routes.player_bp)
app.register_blueprint(admin_routes.admin_bp)

@app.route('/')
def index():
    return "Serveur Flask opérationnel"

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)


def api_blueprint():
    return None