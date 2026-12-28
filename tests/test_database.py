import pytest
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash

from estensioni import db
from models import Utente, Scansione, BadgeOttenuto
from parti.principale import utente_per_template, percentuale_corrette


def nuovo_utente(email="test@cyclebin.it"):
    return Utente(
        email=email,
        password_hash=generate_password_hash("password123"),
        nome="Test",
        comune="Bari",
    )


def salva(oggetto):
    db.session.add(oggetto)
    db.session.commit()
    return oggetto


def test_utente_salvato_e_riletto(app):
    id_utente = salva(nuovo_utente()).id
    db.session.expunge_all()  # così la riga viene riletta dal database

    letto = db.session.get(Utente, id_utente)

    assert letto.email == "test@cyclebin.it"
    assert letto.nome == "Test"
    assert letto.comune == "Bari"
    assert letto.xp == 0
    assert letto.tappa_attuale == 1
    assert letto.is_admin is False


def test_email_duplicata_non_ammessa(app):
    salva(nuovo_utente())

    with pytest.raises(IntegrityError):
        salva(nuovo_utente())


def test_scansione_compare_tra_quelle_dell_utente(app):
    utente = salva(nuovo_utente())
    scansione = salva(Scansione(
        utente_id=utente.id,
        percorso_foto="uploads/prova.jpg",
        oggetto="Bottiglia",
        materiale="Plastica",
        categoria="plastica",
        bidone="Plastica",
        spiegazione="Va nella plastica.",
    ))

    assert utente.scansioni == [scansione]


def test_utente_per_template_ha_tutte_le_chiavi(app):
    dati = utente_per_template(salva(nuovo_utente()))

    assert set(dati) == {
        "nome", "avatar", "xp", "iscritto_da", "giorni_di_fila",
        "oggetti_riconosciuti", "risposte_corrette", "tappa_attuale",
    }
    assert dati["oggetti_riconosciuti"] == 0


def test_stesso_badge_non_si_ottiene_due_volte(app):
    utente = salva(nuovo_utente())
    salva(BadgeOttenuto(utente_id=utente.id, codice_badge="esperto"))

    with pytest.raises(IntegrityError):
        salva(BadgeOttenuto(utente_id=utente.id, codice_badge="esperto"))


def test_cancellando_l_utente_si_cancellano_scansioni_e_badge(app):
    utente = salva(nuovo_utente())
    salva(Scansione(
        utente_id=utente.id,
        percorso_foto="uploads/prova.jpg",
        oggetto="Bottiglia",
        materiale="Plastica",
        categoria="plastica",
        bidone="Plastica",
        spiegazione="Va nella plastica.",
    ))
    salva(BadgeOttenuto(utente_id=utente.id, codice_badge="esperto"))

    db.session.delete(utente)
    db.session.commit()

    assert Scansione.query.count() == 0
    assert BadgeOttenuto.query.count() == 0


def test_percentuale_corrette():
    assert percentuale_corrette(0, 0) == 0
    assert percentuale_corrette(92, 100) == 92
    assert percentuale_corrette(2, 3) == 67
