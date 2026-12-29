import re
from functools import wraps
from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from estensioni import db, login_manager
from models import Utente
from servizi.dati_comuni import REGOLE_COMUNI
from servizi.immagini import elimina_foto
from servizi.regole_gioco import info_livello

account = Blueprint("account", __name__)

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PAGINE_LIBERE = {"account.login", "account.registrazione", "static"}
COMUNI = list(REGOLE_COMUNI)  # i nomi dei comuni di cui abbiamo le regole
login_manager.login_view = "account.login"
login_manager.login_message = "Accedi per continuare."


@login_manager.user_loader
def carica_utente(id_utente):
    return db.session.get(Utente, int(id_utente))


@account.before_app_request
def richiedi_login():
    if request.endpoint is None or request.endpoint in PAGINE_LIBERE:
        return None
    if not current_user.is_authenticated:
        return redirect(url_for("account.login"))
    return None


def admin_richiesto(funzione):
    @wraps(funzione)
    def controllata(*args, **kwargs):
        if not current_user.is_authenticated:
            return login_manager.unauthorized()
        if not current_user.is_admin:
            abort(403)
        return funzione(*args, **kwargs)
    return controllata


# --- Validazione pura (senza database) ---

def valida_profilo(nome, comune):
    """Controlla nome e comune. Restituisce la lista degli errori."""
    errori = []
    nome = (nome or "").strip()
    comune = (comune or "").strip()

    if not (2 <= len(nome) <= 30):
        errori.append("Il nome deve avere tra 2 e 30 caratteri.")
    if comune not in COMUNI:
        errori.append("Seleziona un comune dalla lista.")

    return errori


def valida_registrazione(nome, email, password, conferma, comune):
    """Restituisce la lista dei messaggi di errore. Lista vuota = dati validi."""
    errori = valida_profilo(nome, comune)

    email = (email or "").strip().lower()
    password = password or ""
    conferma = conferma or ""

    if not EMAIL_REGEX.match(email):
        errori.append("Inserisci un indirizzo email valido.")
    if len(password) < 8:
        errori.append("La password deve avere almeno 8 caratteri.")
    if password != conferma:
        errori.append("Le due password non coincidono.")

    return errori


def valida_nuova_password(password_attuale, nuova_password, conferma):
    """Valida il cambio password nelle impostazioni."""
    errori = []

    password_attuale = password_attuale or ""
    nuova_password = nuova_password or ""
    conferma = conferma or ""

    if not password_attuale:
        errori.append("Inserisci la password attuale.")
    if len(nuova_password) < 8:
        errori.append("La nuova password deve avere almeno 8 caratteri.")
    if nuova_password != conferma:
        errori.append("La conferma non coincide con la nuova password.")

    return errori


# --- Route ---

@account.route("/registrazione", methods=["GET", "POST"])
def registrazione():
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        conferma = request.form.get("conferma", "")
        comune = request.form.get("comune", "").strip()

        errori = valida_registrazione(nome, email, password, conferma, comune)

        if not errori:
            esistente = db.session.execute(
                db.select(Utente).filter_by(email=email)
            ).scalar_one_or_none()
            if esistente:
                errori.append("Questa email è già registrata.")

        if errori:
            for errore in errori:
                flash(errore, "danger")
            return render_template(
                "registrazione.html", nome=nome, email=email, comune=comune, comuni=COMUNI
            )

        nuovo_utente = Utente(
            nome=nome,
            email=email,
            password_hash=generate_password_hash(password),
            comune=comune,
        )
        db.session.add(nuovo_utente)
        db.session.commit()

        login_user(nuovo_utente)
        return redirect(url_for("principale.home"))

    return render_template("registrazione.html", nome="", email="", comune="", comuni=COMUNI)

@account.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        ricordami = bool(request.form.get("ricordami"))

        utente = db.session.execute(
            db.select(Utente).filter_by(email=email)
        ).scalar_one_or_none()

        if utente and check_password_hash(utente.password_hash, password):
            login_user(utente, remember=ricordami)
            return redirect(url_for("principale.home"))

        flash("Email o password errati.", "danger")
        return render_template("login.html", email=email)

    return render_template("login.html", email="")


@account.route("/logout")
def logout():
    logout_user()
    flash("Hai effettuato il logout.", "info")
    return redirect(url_for("account.login"))


@account.route("/impostazioni", methods=["GET", "POST"])
def impostazioni():
    nome = current_user.nome
    comune = current_user.comune

    if request.method == "POST":
        azione = request.form.get("azione")

        if azione == "profilo":
            nome = request.form.get("nome", "").strip()
            comune = request.form.get("comune", "").strip()
            errori = valida_profilo(nome, comune)

            if errori:
                for errore in errori:
                    flash(errore, "danger")
            else:
                current_user.nome = nome
                current_user.comune = comune
                db.session.commit()
                flash("Profilo aggiornato con successo.", "success")
                return redirect(url_for("account.impostazioni"))

        elif azione == "password":
            password_attuale = request.form.get("password_attuale", "")
            nuova_password = request.form.get("nuova_password", "")
            conferma = request.form.get("conferma", "")

            errori = valida_nuova_password(password_attuale, nuova_password, conferma)
            if not errori and not check_password_hash(current_user.password_hash, password_attuale):
                errori.append("La password attuale non è corretta.")

            if errori:
                for errore in errori:
                    flash(errore, "danger")
            else:
                current_user.password_hash = generate_password_hash(nuova_password)
                db.session.commit()
                flash("Password aggiornata con successo.", "success")
                return redirect(url_for("account.impostazioni"))

    return render_template("impostazioni.html", nome=nome, comune=comune, comuni=COMUNI)


@account.route("/elimina-account", methods=["POST"])
def elimina_account():
    if not check_password_hash(current_user.password_hash, request.form.get("password", "")):
        flash("Password errata: l'account non è stato eliminato.", "danger")
        return redirect(url_for("account.impostazioni"))

    utente = db.session.get(Utente, current_user.id)
    foto = [s.percorso_foto for s in utente.scansioni]

    logout_user()
    db.session.delete(utente)  # con lui spariscono scansioni, badge e quiz
    db.session.commit()
    for percorso in foto:
        elimina_foto(percorso, current_app.config["CARTELLA_FOTO"])

    flash("Il tuo account è stato eliminato.", "info")
    return redirect(url_for("account.login"))


@account.route("/admin")
@admin_richiesto
def admin():
    utenti = db.session.execute(
        db.select(Utente).order_by(Utente.creato_il.desc())
    ).scalars().all()

    righe = []
    for u in utenti:
        livello_attuale, _ = info_livello(u.xp)
        righe.append({
            "utente": u,
            "livello_numero": livello_attuale["numero"],
            "livello_nome": livello_attuale["nome"],
            "num_scansioni": len(u.scansioni),
        })

    totale_scansioni = sum(r["num_scansioni"] for r in righe)
    return render_template(
        "admin.html", righe=righe, totale_scansioni=totale_scansioni
    )

@account.app_errorhandler(403)
def accesso_negato(errore):
    return render_template("403.html"), 403
