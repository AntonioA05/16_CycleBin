# Pagine principali: Home, Profilo (DA FARE: Foto)
from flask import Blueprint, render_template

# Dati finti (DA FARE: sostituire con il database)
from dati_finti import utente, missione, badge_ottenuti, tappe

from regole_gioco import info_livello

# Il Blueprint di questa parte: "principale" è il suo nome
principale = Blueprint("principale", __name__)


# Colore della fiamma in base ai giorni di fila
def colore_fiamma(giorni):
    if giorni >= 30:
        return "viola"
    elif giorni >= 14:
        return "blu"
    elif giorni >= 7:
        return "rosso"
    elif giorni >= 3:
        return "arancio"
    else:
        return "giallo"


 #Restituisce una copia dell'utente con in più i campi del livello, calcolati dagli XP.
def completa_utente(utente):
    attuale, prossimo = info_livello(utente["xp"])

    if prossimo is None:              # ultimo livello: non c'è un obiettivo successivo
        xp_prossimo = None
    else:
        xp_prossimo = prossimo["xp_minimi"]

    return {
        **utente,
        "livello": attuale["numero"],
        "nome_livello": attuale["nome"],
        "xp_livello_attuale": attuale["xp_minimi"],
        "xp_prossimo_livello": xp_prossimo,
    }




# Mappa delle tappe: posizioni a zig-zag (in %) e distanza verticale (in px)
COLONNE = [50, 70, 50, 30]
DISTANZA = 82


# Calcola posizione e stato di ogni tappa, più i puntini tra una tappa e l'altra
def prepara_mappa(tappe, tappa_attuale):
    tappe_mappa = []
    puntini = []

    for i, tappa in enumerate(tappe):
        left = COLONNE[i % len(COLONNE)]
        top = i * DISTANZA

        if tappa["numero"] < tappa_attuale:
            stato = "completata"
        elif tappa["numero"] == tappa_attuale:
            stato = "attuale"
        else:
            stato = "bloccata"

        tappe_mappa.append({**tappa, "left": left, "top": top, "stato": stato})

        # Tre puntini verso la tappa successiva (tranne dopo l'ultima)
        if i < len(tappe) - 1:
            left_dopo = COLONNE[(i + 1) % len(COLONNE)]
            centro = (left + left_dopo) // 2
            passo = 2 if left_dopo > left else -2
            spento = tappe[i + 1]["numero"] > tappa_attuale

            for j in range(3):
                puntini.append({
                    "left": centro + (j - 1) * passo,
                    "top": top + 65 + j * 8,
                    "spento": spento,
                })

    return tappe_mappa, puntini


# Pagina Home
@principale.route("/")
def home():
    utente_completo = completa_utente(utente)
    tappe_mappa, puntini = prepara_mappa(tappe, utente_completo["tappa_attuale"])
    return render_template(
        "home.html",
        utente=utente_completo,
        missione=missione,
        tappe=tappe_mappa,
        puntini=puntini,
    )


@principale.route("/profilo")
def profilo():
    utente_completo = completa_utente(utente)
    xp = utente_completo["xp"]
    inizio = utente_completo["xp_livello_attuale"]
    fine = utente_completo["xp_prossimo_livello"]

    if fine is None:                  # ultimo livello: barra piena
        percentuale_xp = 100
        xp_mancanti = 0
    else:
        fatti = xp - inizio           # XP guadagnati dentro questo livello
        costo = fine - inizio         # XP che costa l'intero livello
        percentuale_xp = round(fatti / costo * 100)
        xp_mancanti = fine - xp

    return render_template(
        "profilo.html",
        utente=utente_completo,
        percentuale_xp=percentuale_xp,
        xp_mancanti=xp_mancanti,
        colore_fiamma=colore_fiamma(utente_completo["giorni_di_fila"]),
        badge_ottenuti=badge_ottenuti,
    )
# DA FARE: pagina Foto (scatta o carica una foto, la manda all'IA)