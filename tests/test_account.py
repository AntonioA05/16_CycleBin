from werkzeug.security import generate_password_hash

from estensioni import db
from models import Utente
from parti.account import valida_nuova_password, valida_registrazione


def crea_utente(email="mario@cyclebin.it", password="password123", is_admin=False):
    utente = Utente(
        nome="Mario",
        email=email,
        password_hash=generate_password_hash(password),
        comune="Bari",
        is_admin=is_admin,
    )
    db.session.add(utente)
    db.session.commit()
    return utente


def fai_login(client, email, password):
    return client.post(
        "/login",
        data={"email": email, "password": password},
    )


# --- Test sulle funzioni di validazione pura ---

def test_valida_registrazione_dati_giusti():
    errori = valida_registrazione(
        "Mario", "mario@esempio.it", "segreta123", "segreta123", "Bari"
    )
    assert errori == []


def test_valida_registrazione_lunghezza_password():
    errori_7 = valida_registrazione(
        "Mario", "mario@esempio.it", "1234567", "1234567", "Bari"
    )
    errori_8 = valida_registrazione(
        "Mario", "mario@esempio.it", "12345678", "12345678", "Bari"
    )
    assert len(errori_7) == 1
    assert errori_8 == []


def test_valida_registrazione_errori_singoli():
    # Conferma diversa
    assert len(valida_registrazione(
        "Mario", "mario@esempio.it", "segreta123", "diversa123", "Bari"
    )) == 1
    # Email senza @
    assert len(valida_registrazione(
        "Mario", "marioesempio.it", "segreta123", "segreta123", "Bari"
    )) == 1
    # Comune vuoto
    assert len(valida_registrazione(
        "Mario", "mario@esempio.it", "segreta123", "segreta123", ""
    )) == 1


def test_valida_nuova_password():
    assert valida_nuova_password("vecchia123", "nuova1234", "nuova1234") == []
    assert len(valida_nuova_password("", "nuova1234", "nuova1234")) == 1
    assert len(valida_nuova_password("vecchia123", "corta", "corta")) == 1
    assert len(valida_nuova_password("vecchia123", "nuova1234", "diversa12")) == 1


# --- Test sulle route (usano client e database temporaneo di conftest.py) ---

def test_post_registrazione_crea_utente_con_password_cifrata(client):
    risposta = client.post(
        "/registrazione",
        data={
            "nome": "Giulia",
            "email": "giulia@cyclebin.it",
            "comune": "Gioia del Colle",
            "password": "passwordSegreta1",
            "conferma": "passwordSegreta1",
        },
    )

    assert risposta.status_code == 302

    utente = db.session.execute(
        db.select(Utente).filter_by(email="giulia@cyclebin.it")
    ).scalar_one_or_none()

    assert utente is not None
    assert utente.nome == "Giulia"
    assert utente.comune == "Gioia del Colle"
    assert utente.password_hash != "passwordSegreta1"


def test_login_con_password_sbagliata_non_collega_utente(client):
    crea_utente(email="mario@cyclebin.it", password="passwordGiusta")

    risposta = fai_login(client, "mario@cyclebin.it", "passwordSbagliata")
    assert risposta.status_code == 200
    assert b"Email o password errati." in risposta.data

    # Verifica che non sia collegato: una pagina protetta rimanda al login
    protetta = client.get("/impostazioni")
    assert protetta.status_code == 302
    assert "/login" in protetta.headers["Location"]


def test_profilo_senza_login_reindirizza_al_login(client):
    risposta = client.get("/profilo")

    assert risposta.status_code == 302
    assert "/login" in risposta.headers["Location"]


def test_admin_bloccato_per_utente_normale_e_aperto_per_admin(client):
    crea_utente(email="normale@cyclebin.it", password="password123", is_admin=False)
    crea_utente(email="admin@cyclebin.it", password="password123", is_admin=True)

    # Utente normale -> 403 Forbidden
    fai_login(client, "normale@cyclebin.it", "password123")
    risposta_normale = client.get("/admin")
    assert risposta_normale.status_code == 403

    # Logout e accesso come admin -> 200 OK
    client.get("/logout")
    fai_login(client, "admin@cyclebin.it", "password123")
    risposta_admin = client.get("/admin")
    assert risposta_admin.status_code == 200
    assert b"Pannello Admin" in risposta_admin.data