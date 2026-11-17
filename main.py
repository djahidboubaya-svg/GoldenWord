"""
Golden Word - Educational Outreach Agent (الكلمة الذهبية)
Main Application Server Entrypoint
Runs at http://127.0.0.1:8000
"""

import os
import sys
import threading
import time
import webbrowser

from config import Config
from database import init_db
from app import app


def open_browser(port: int):
    """Opens browser after server is ready; application continues running even if browser is closed."""
    time.sleep(1.5)
    url = f"http://{Config.HOST}:{port}"
    try:
        webbrowser.open(url)
        print(f"✅ Navigateur ouvert automatiquement sur : {url}")
    except Exception as e:
        print(f"⚠️ Note : Ouverture automatique du navigateur non disponible ({e}), accédez à {url}")


def main():
    print("=" * 70)
    print("🌟 DÉMARRAGE DE L'AGENT IA DE PROSPECTION – الكلمة الذهبية (GOLDEN WORD)")
    print("=" * 70)
    print(f"🔗 Lien officiel obligatoire : {Config.MANDATORY_OFFICIAL_URL}")
    print(f"🛡️ Mode sécurisé : {'DRAFT ONLY (Par défaut)' if Config.GMAIL_DRAFT_ONLY_MODE else 'Envoi direct autorisé'}")
    print("💾 Initialisation de la base de données persistante SQLite...")

    # 1. Initialize DB and seed Wilayas/Communes/Sources
    init_db()

    # Auto-seed all 58 wilayas if database is fresh
    try:
        from database import SessionLocal, Establishment
        db_check = SessionLocal()
        count = db_check.query(Establishment).count()
        if count < 100:
            print("🇩🇿 Premier démarrage : Initialisation automatique des établissements des 58 Wilayas...")
            from populate_all_wilayas import populate
            populate()
        db_check.close()
    except Exception as e:
        print(f"Note sur l'auto-initialisation : {e}")

    port = Config.PORT
    host = Config.HOST
    url = f"http://{host}:{port}"

    print(f"🚀 Serveur web opérationnel à l'adresse : {url}")
    print("📌 L'application continue à fonctionner en arrière-plan même si le navigateur est fermé.")
    print("=" * 70)

    # 2. Launch browser asynchronously
    threading.Thread(target=open_browser, args=(port,), daemon=True).start()

    # 3. Start server
    try:
        from waitress import serve
        print("⚡ Serveur de production Waitress actif...")
        serve(app, host=host, port=port, threads=8)
    except ImportError:
        print("ℹ️ Démarrage via le serveur Werkzeug standard...")
        app.run(host=host, port=port, debug=Config.DEBUG, use_reloader=False)


if __name__ == "__main__":
    main()
