# Account: login, registrazione, impostazioni, pagina admin
from flask import Blueprint, render_template

account = Blueprint("account", __name__)


# DA FARE: pagina di login
#   @account.route("/login", methods=["GET", "POST"])
#   GET  -> mostra il form (templates/login.html)
#   POST -> controlla email e password, poi manda alla Home

# DA FARE: pagina di registrazione (/registrazione)
#   salvare la password CIFRATA, mai in chiaro

# DA FARE: logout (/logout)

# DA FARE: impostazioni del profilo (/impostazioni)

# DA FARE: pagina admin (/admin)
#   solo per l'amministratore: elenco utenti e statistiche dell'app