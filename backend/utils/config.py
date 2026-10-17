import os

basedir = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(basedir, '..', '..', 'instance', 'game.db')

class Config:
    TEMPLATES_FOLDER = None
    STATIC_FOLDER = None
    SQLALCHEMY_DATABASE_URI = 'sqlite:///instance/game.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = 'your_secret_key'

