# Gioco: tappe del percorso, quiz, esito, livelli e badge
from flask import Blueprint, render_template

gioco = Blueprint("gioco", __name__)


# DA FARE: pagina di una tappa del percorso
#   @gioco.route("/tappa/<int:numero>")
#   <int:numero> prende il numero dall'indirizzo: /tappa/3 -> numero = 3

# DA FARE: quiz dopo la scansione ("Dove lo butteresti?" + 2 domande)

# DA FARE: pagina di esito (risposte, XP guadagnati, badge sbloccati)

# DA FARE: logica dei livelli (quanti XP servono per ogni livello)

# DA FARE: assegnazione dei badge (controllo soglie dopo ogni azione)