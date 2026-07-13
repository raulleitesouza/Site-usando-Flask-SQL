import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    # Chave secreta usada para sessões, login, etc. Troque isso em produção!
    SECRET_KEY = os.environ.get("SECRET_KEY", "troque-esta-chave-em-producao")

    # Banco de dados SQLite (arquivo local). Depois dá pra trocar por
    # PostgreSQL/MySQL só mudando essa string.
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(BASE_DIR, "instance", "banco.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
