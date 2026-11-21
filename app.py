# app.py: crea l'applicazione e aggancia le varie parti
from flask import Flask

from parti.principale import principale
from parti.account import account
from parti.gioco import gioco

# Crea l'applicazione
app = Flask(__name__)

# Registra le parti (Blueprint)
app.register_blueprint(principale)
app.register_blueprint(account)
app.register_blueprint(gioco)