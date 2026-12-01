from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()
# Segnaposto finché Luca non aggiunge il vero user_loader in parti/account.py
@login_manager.user_loader
def _carica_utente_temporaneo(id_utente):
    return None