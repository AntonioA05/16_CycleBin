# Pagine principali: Home, Profilo (DA FARE: Foto)
from flask import Blueprint, render_template

# Dati finti (DA FARE: sostituire con il database)
from dati_finti import utente, missione, badge_ottenuti, tappe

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
    tappe_mappa, puntini = prepara_mappa(tappe, utente["tappa_attuale"])

    return render_template(
        "home.html",
        utente=utente,
        missione=missione,
        tappe=tappe_mappa,
        puntini=puntini,
    )

# Pagina Profilo
@principale.route("/profilo")
def profilo():
    # Calcoli per la barra degli XP
    percentuale_xp = round(utente["xp"] / utente["xp_prossimo_livello"] * 100)
    xp_mancanti = utente["xp_prossimo_livello"] - utente["xp"]

    return render_template(
        "profilo.html",
        utente=utente,
        percentuale_xp=percentuale_xp,
        xp_mancanti=xp_mancanti,
        colore_fiamma=colore_fiamma(utente["giorni_di_fila"]),
        badge_ottenuti=badge_ottenuti,
    )



# DA FARE: pagina Foto (scatta o carica una foto, la manda all'IA)