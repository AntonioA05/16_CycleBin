from datetime import datetime
from flask_login import UserMixin
from estensioni import db


class Utente(UserMixin, db.Model):
    __tablename__ = "utente"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    nome = db.Column(db.String(50), nullable=False)
    comune = db.Column(db.String(60), nullable=False)
    avatar = db.Column(db.String(120), default="img/avatar/predefinito.png", nullable=False)
    xp = db.Column(db.Integer, default=0, nullable=False)
    giorni_di_fila = db.Column(db.Integer, default=0, nullable=False)
    ultimo_giorno_attivo = db.Column(db.Date, nullable=True)
    tappa_attuale = db.Column(db.Integer, default=1, nullable=False)
    risposte_corrette = db.Column(db.Integer, default=0, nullable=False)
    risposte_totali = db.Column(db.Integer, default=0, nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    creato_il = db.Column(db.DateTime, default=datetime.now, nullable=False)

    # cascade: cancellando un utente si cancellano anche le sue righe collegate
    scansioni = db.relationship("Scansione", backref="utente", lazy=True,
                                cascade="all, delete-orphan")
    badge = db.relationship("BadgeOttenuto", backref="utente", lazy=True,
                            cascade="all, delete-orphan")
    quiz = db.relationship("RisultatoQuiz", backref="utente", lazy=True,
                           cascade="all, delete-orphan")


class Scansione(db.Model):
    __tablename__ = "scansione"

    id = db.Column(db.Integer, primary_key=True)
    utente_id = db.Column(db.Integer, db.ForeignKey("utente.id"), nullable=False, index=True)
    percorso_foto = db.Column(db.String(200), nullable=False)
    oggetto = db.Column(db.String(100), nullable=False)
    materiale = db.Column(db.String(50), nullable=False)
    categoria = db.Column(db.String(30), nullable=False)  # stessi codici di RegolaComune
    bidone = db.Column(db.String(50), nullable=False)
    spiegazione = db.Column(db.Text, nullable=False)
    data = db.Column(db.DateTime, default=datetime.now, nullable=False)


class BadgeOttenuto(db.Model):
    __tablename__ = "badge_ottenuto"
    __table_args__ = (
        db.UniqueConstraint("utente_id", "codice_badge", name="uq_utente_badge"),
    )

    id = db.Column(db.Integer, primary_key=True)
    utente_id = db.Column(db.Integer, db.ForeignKey("utente.id"), nullable=False, index=True)
    codice_badge = db.Column(db.String(50), nullable=False)
    data = db.Column(db.DateTime, default=datetime.now, nullable=False)


class RisultatoQuiz(db.Model):
    """Una riga per ogni quiz completato: dopo una foto oppure di una tappa."""
    __tablename__ = "risultato_quiz"

    id = db.Column(db.Integer, primary_key=True)
    utente_id = db.Column(db.Integer, db.ForeignKey("utente.id"), nullable=False, index=True)
    scansione_id = db.Column(db.Integer, db.ForeignKey("scansione.id"), nullable=True)
    tappa = db.Column(db.Integer, nullable=True)
    corrette = db.Column(db.Integer, nullable=False)
    totale = db.Column(db.Integer, nullable=False)
    xp_guadagnati = db.Column(db.Integer, default=0, nullable=False)
    data = db.Column(db.DateTime, default=datetime.now, nullable=False)


class Domanda(db.Model):
    __tablename__ = "domanda"

    id = db.Column(db.Integer, primary_key=True)
    testo = db.Column(db.Text, nullable=False)
    materiale = db.Column(db.String(50), nullable=False)
    opzioni = db.Column(db.JSON, nullable=False)
    indice_corretta = db.Column(db.Integer, nullable=False)
    spiegazione = db.Column(db.Text, nullable=False)
    tappa = db.Column(db.Integer, nullable=True)
    attiva = db.Column(db.Boolean, default=True, nullable=False)


class RegolaComune(db.Model):
    """Dice in quale contenitore va una categoria di rifiuti in un certo comune."""
    __tablename__ = "regola_comune"
    __table_args__ = (
        db.UniqueConstraint("comune", "categoria", name="uq_comune_categoria"),
    )

    id = db.Column(db.Integer, primary_key=True)
    comune = db.Column(db.String(60), nullable=False)
    categoria = db.Column(db.String(30), nullable=False)
    contenitore = db.Column(db.String(60), nullable=False)
