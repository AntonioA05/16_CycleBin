# Gioco: tappe del percorso, quiz, esito, livelli e badge
from flask import Blueprint, abort, redirect, render_template, request, session, url_for
from flask_login import current_user

from estensioni import db
from models import Domanda, RegolaComune, RisultatoQuiz, Scansione
from servizi.progressi import aggiorna_progressi
from servizi.regole_gioco import BADGE, TAPPE
from servizi.quiz import (calcola_xp, conta_corrette, crea_opzioni, domande_della_tappa,
                          mescola_opzioni, scegli_domande)

gioco = Blueprint("gioco", __name__)

GIUSTE_PER_SUPERARE = 2  # risposte giuste (su 3) per superare una tappa


@gioco.route("/quiz/<int:id_scansione>", methods=["GET", "POST"])
def quiz(id_scansione):
    """Quiz dopo la foto: "Dove lo butteresti?" più 2 domande sulla categoria."""
    scansione = db.session.get(Scansione, id_scansione)
    if scansione is None or scansione.utente_id != current_user.id:
        abort(404)

    # Un solo quiz per scansione: se è già stato fatto, niente altri XP
    if RisultatoQuiz.query.filter_by(scansione_id=scansione.id).first():
        return redirect(url_for("principale.risultato", id_scansione=scansione.id))

    if request.method == "POST" and "domande_quiz" in session:
        return correggi_quiz(scansione)

    # Le domande sono casuali: ne ricordo i numeri per correggere proprio queste
    domande = scegli_domande(scansione.categoria, 2)
    session["domande_quiz"] = [d.id for d in domande]

    # Risposte possibili per "Dove lo butteresti?": i contenitori del comune
    regole = RegolaComune.query.filter_by(comune=current_user.comune).all()
    opzioni = crea_opzioni(scansione.bidone, [r.contenitore for r in regole])

    return render_template("quiz.html", scansione=scansione, opzioni=opzioni,
                           domande=mescola_opzioni(domande))


def correggi_quiz(scansione):
    """Corregge le risposte inviate, salva il quiz e mostra l'esito."""
    # Rileggo quali domande erano nella pagina
    domande = [db.session.get(Domanda, numero) for numero in session.pop("domande_quiz")]

    # La prima domanda è quella sul contenitore, poi quelle del database
    righe = [{
        "testo": "Dove lo butteresti?",
        "risposta": request.form.get("contenitore"),
        "giusta": scansione.bidone,
        "spiegazione": scansione.spiegazione,
    }]
    righe += leggi_risposte(domande)

    return salva_quiz(righe, scansione_id=scansione.id)


@gioco.route("/tappa/<int:numero>", methods=["GET", "POST"])
def tappa(numero):
    """Quiz di una tappa del percorso: domande fisse, decise da noi."""
    domande = domande_della_tappa(numero)
    if numero > current_user.tappa_attuale or not domande:
        abort(404)  # tappa ancora bloccata o inesistente

    if request.method == "GET":
        # Le liste si contano da 0: la tappa 1 è in posizione 0
        return render_template("quiz.html", titolo=TAPPE[numero - 1]["nome"],
                               domande=mescola_opzioni(domande))

    righe = leggi_risposte(domande)
    if numero < current_user.tappa_attuale:
        return mostra_esito(righe, xp=0, messaggio="Ripasso: questa tappa l'avevi già superata.")
    return salva_quiz(righe, numero_tappa=numero)


def leggi_risposte(domande):
    """Per ogni domanda mette insieme risposta dell'utente, risposta giusta e spiegazione."""
    return [{
        "testo": d.testo,
        "risposta": request.form.get(f"domanda_{d.id}"),
        "giusta": d.opzioni[d.indice_corretta],
        "spiegazione": d.spiegazione,
    } for d in domande]


def conta_giuste(righe):
    return conta_corrette([r["risposta"] for r in righe], [r["giusta"] for r in righe])


def salva_quiz(righe, scansione_id=None, numero_tappa=None):
    """Conta le giuste, assegna XP e badge, salva tutto e mostra l'esito."""
    corrette = conta_giuste(righe)
    xp = calcola_xp(corrette, len(righe))
    messaggio = None

    if numero_tappa is not None:
        if corrette >= GIUSTE_PER_SUPERARE:
            current_user.tappa_attuale += 1  # sblocca la prossima
            messaggio = "Tappa superata!"
        else:
            xp = 0
            messaggio = f"Servono almeno {GIUSTE_PER_SUPERARE} risposte giuste: riprova!"

    db.session.add(RisultatoQuiz(utente_id=current_user.id, scansione_id=scansione_id,
                                 tappa=numero_tappa, corrette=corrette, totale=len(righe), xp_guadagnati=xp))
    current_user.xp += xp
    current_user.risposte_corrette += corrette
    current_user.risposte_totali += len(righe)
    nuovi_badge = aggiorna_progressi(current_user)  # dopo gli XP: un badge dipende dal livello
    db.session.commit()

    return mostra_esito(righe, xp, messaggio, nuovi_badge)


def mostra_esito(righe, xp, messaggio=None, nuovi_badge=()):
    """Apre la pagina di esito, uguale per foto e tappe."""
    return render_template("esito.html", righe=righe, corrette=conta_giuste(righe), xp=xp,
                           messaggio=messaggio, nuovi_badge=[BADGE[codice] for codice in nuovi_badge])
