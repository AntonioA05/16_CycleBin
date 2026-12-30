# Pagine principali: Home, Profilo, Foto
from datetime import date
from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user

from estensioni import db
from models import Scansione
from servizi.ai_service import ErroreRiconoscimento, riconosci_rifiuto
from servizi.comuni import trova_contenitore
from servizi.immagini import prepara_immagine, salva_foto
from servizi.regole_gioco import info_livello, TAPPE, BADGE

principale = Blueprint("principale", __name__)

MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno",
        "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]

OBIETTIVO_MISSIONE_GIORNALIERA = 3
XP_MISSIONE = 20


def percentuale_corrette(corrette, totali):
    """Percentuale di risposte giuste; 0 se non si è ancora risposto a niente."""
    if totali == 0:
        return 0
    return round(corrette / totali * 100)


def utente_per_template(utente):
    """Trasforma un Utente del database in un dizionario con le chiavi usate dai template."""
    return {
        "nome": utente.nome,
        "avatar": utente.avatar,
        "xp": utente.xp,
        "iscritto_da": MESI[utente.creato_il.month - 1],
        "giorni_di_fila": utente.giorni_di_fila,
        "oggetti_riconosciuti": len(utente.scansioni),
        "risposte_corrette": percentuale_corrette(utente.risposte_corrette,
                                                  utente.risposte_totali),
        "tappa_attuale": utente.tappa_attuale,
    }


def badge_per_template(utente):
    """Per ogni badge ottenuto prende nome, descrizione, icona e colore dal dizionario BADGE."""
    return [BADGE[b.codice_badge] for b in utente.badge if b.codice_badge in BADGE]


def conta_scansioni(utente, giorno):
    """Quante scansioni ha fatto l'utente in quel giorno."""
    return sum(1 for s in utente.scansioni if s.data.date() == giorno)


def missione_giornaliera(utente, oggi=None):
    """Calcola l'avanzamento della missione giornaliera dalle scansioni fatte nel giorno indicato."""
    if oggi is None:
        oggi = date.today()
    scansioni_oggi = conta_scansioni(utente, oggi)
    titolo = f"Scansiona {OBIETTIVO_MISSIONE_GIORNALIERA} oggetti"
    if scansioni_oggi >= OBIETTIVO_MISSIONE_GIORNALIERA:
        titolo = "Missione completata!"

    return {
        "titolo": titolo,
        "fatti": min(scansioni_oggi, OBIETTIVO_MISSIONE_GIORNALIERA),
        "obiettivo": OBIETTIVO_MISSIONE_GIORNALIERA,
    }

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


def completa_utente(utente):
    """Restituisce una copia dell'utente con in più i campi del livello, calcolati dagli XP."""
    attuale, prossimo = info_livello(utente["xp"])

    if prossimo is None:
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


def calcola_barra_xp(utente):
    """Dato l'utente completato, restituisce i dati della barra XP relativi al livello attuale."""
    xp = utente["xp"]
    inizio = utente["xp_livello_attuale"]
    fine = utente["xp_prossimo_livello"]

    xp_fatti = xp - inizio               # XP fatti dentro questo livello (parte da 0)

    if fine is None:                     # ultimo livello: nessun obiettivo
        xp_livello = None
        xp_mancanti = 0
        percentuale = 100
    else:
        xp_livello = fine - inizio       # quanto costa il livello
        xp_mancanti = xp_livello - xp_fatti
        percentuale = round(xp_fatti / xp_livello * 100)

    return percentuale, xp_fatti, xp_livello, xp_mancanti


# Mappa delle tappe: posizioni a zig-zag (in %) e distanza verticale (in px)
COLONNE = [50, 70, 50, 30]
DISTANZA = 82


# Calcola posizione e stato di ogni tappa, più i puntini tra una tappa e l'altra
def prepara_mappa(tappe, tappa_attuale):
    tappe_mappa = []
    puntini = []

    for i in range(len(tappe)):
        tappa = tappe[i]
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


@principale.route("/")
def home():
    utente = current_user
    utente_completo = completa_utente(utente_per_template(utente))
    tappe_mappa, puntini = prepara_mappa(TAPPE, utente_completo["tappa_attuale"])
    return render_template(
        "home.html",
        utente=utente_completo,
        missione=missione_giornaliera(utente),
        tappe=tappe_mappa,
        puntini=puntini,
    )


@principale.route("/profilo")
def profilo():
    utente = current_user
    utente_completo = completa_utente(utente_per_template(utente))
    percentuale_xp, xp_fatti, xp_livello, xp_mancanti = calcola_barra_xp(utente_completo)

    # Ultime 5 scansioni
    ultime_scansioni = (Scansione.query.filter_by(utente_id=utente.id)
                        .order_by(Scansione.data.desc()).limit(5).all())

    return render_template(
        "profilo.html",
        utente=utente_completo,
        percentuale_xp=percentuale_xp,
        xp_fatti=xp_fatti,
        xp_livello=xp_livello,
        xp_mancanti=xp_mancanti,
        colore_fiamma=colore_fiamma(utente_completo["giorni_di_fila"]),
        badge_ottenuti=badge_per_template(utente),
        ultime_scansioni=ultime_scansioni,
    )


@principale.route("/foto", methods=["GET", "POST"])
def foto():
    if request.method == "POST":
        return analizza_foto()
    return render_template("foto.html", missione=missione_giornaliera(current_user))


def analizza_foto():
    """Riconosce l'oggetto nella foto inviata, salva la scansione e apre il quiz."""
    # Il form ha due campi "foto" (Galleria e Scatta): uso quello compilato
    file = None
    for f in request.files.getlist("foto"):
        if f.filename:
            file = f
    if file is None:
        return torna_a_foto("Scegli o scatta una foto.")

    try:
        immagine = prepara_immagine(file.read())
        risultato = riconosci_rifiuto(immagine, "image/jpeg")
    except ValueError as errore:
        return torna_a_foto(str(errore))
    except ErroreRiconoscimento:
        return torna_a_foto("Il riconoscimento non è disponibile. Riprova tra poco.")

    if not risultato.e_un_rifiuto:
        return torna_a_foto("Non vedo un oggetto da buttare. Prova con un'altra foto.")
    if risultato.affidabilita == "bassa":
        return torna_a_foto("Non riesco a capire bene l'oggetto. Prova con una foto più chiara.")
    if risultato.categoria == "nessuna":
        return torna_a_foto(f"Questo oggetto non è ancora supportato: {risultato.oggetto}.")

    contenitore = trova_contenitore(current_user.comune, risultato.categoria)
    if contenitore is None:
        return torna_a_foto(f"Nel tuo comune manca la regola per questo oggetto: {risultato.oggetto}.")

    # Salvo solo se è andato tutto bene
    nome_foto = salva_foto(immagine, current_app.config["CARTELLA_FOTO"])
    scansione = Scansione(
        utente_id=current_user.id,
        percorso_foto="uploads/" + nome_foto,
        oggetto=risultato.oggetto,
        materiale=risultato.materiale,
        categoria=risultato.categoria,
        bidone=contenitore,
        spiegazione=risultato.consiglio,
    )
    db.session.add(scansione)
    db.session.commit()

    # == e non >=: il premio si prende una volta sola al giorno
    if conta_scansioni(current_user, date.today()) == OBIETTIVO_MISSIONE_GIORNALIERA:
        current_user.xp += XP_MISSIONE
        db.session.commit()
        flash(f"Missione completata: +{XP_MISSIONE} XP!", "success")

    if risultato.affidabilita == "media":
        flash("Non sono del tutto sicuro: controlla che l'oggetto sia giusto.", "info")
    return redirect(url_for("gioco.quiz", id_scansione=scansione.id))


def torna_a_foto(messaggio):
    """Mostra un avviso e riporta alla pagina Foto."""
    flash(messaggio, "warning")
    return redirect(url_for("principale.foto"))


@principale.route("/scansione/<int:id_scansione>")
def risultato(id_scansione):
    """Mostra una scansione salvata, solo al suo proprietario."""
    scansione = db.session.get(Scansione, id_scansione)
    if scansione is None or scansione.utente_id != current_user.id:
        abort(404)
    return render_template("risultato.html", scansione=scansione)


@principale.app_errorhandler(413)
def foto_troppo_grande(errore):
    return torna_a_foto("La foto è troppo grande: il massimo è 10 MB.")
