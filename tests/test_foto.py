import io
import os

import pytest
from PIL import Image
from werkzeug.security import generate_password_hash

from estensioni import db
from models import RegolaComune, Scansione, Utente


def crea_utente(email):
    utente = Utente(nome="Mario", email=email, comune="Bari",
                    password_hash=generate_password_hash("password123"))
    db.session.add(utente)
    db.session.commit()
    return utente


def fai_login(client, email):
    client.post("/login", data={"email": email, "password": "password123"})


def crea_foto():
    """Byte di una piccola foto JPEG, creata al volo."""
    buffer = io.BytesIO()
    Image.new("RGB", (50, 50), "green").save(buffer, "JPEG")
    return buffer.getvalue()


def invia(client, dati):
    """Invia un file dalla pagina Foto e segue i redirect fino alla pagina finale."""
    # Come nel browser: due campi "foto", e quello della galleria è vuoto
    risposta = client.post(
        "/foto",
        data={"foto": [(io.BytesIO(b""), ""), (io.BytesIO(dati), "foto.jpg")]},
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    return risposta.get_data(as_text=True)


@pytest.fixture
def collegato(app, client, tmp_path):
    """Client già collegato, con una regola per Bari e le foto in una cartella temporanea."""
    app.config["CARTELLA_FOTO"] = str(tmp_path)
    db.session.add(RegolaComune(comune="Bari", categoria="plastica", contenitore="Plastica e metalli"))
    crea_utente("mario@cyclebin.it")
    fai_login(client, "mario@cyclebin.it")
    return client


def test_foto_riconosciuta_viene_salvata(collegato, tmp_path):
    pagina = invia(collegato, crea_foto())

    # La pagina mostra il contenitore
    assert "Plastica e metalli" in pagina

    # Nel database c'è la scansione, con i dati dell'IA e il contenitore del comune
    scansione = Scansione.query.one()
    assert scansione.utente.email == "mario@cyclebin.it"
    assert scansione.categoria == "plastica"
    assert scansione.bidone == "Plastica e metalli"

    # Su disco c'è una sola foto, con il nome scritto nel database
    assert ["uploads/" + nome for nome in os.listdir(tmp_path)] == [scansione.percorso_foto]


def test_non_si_vede_la_scansione_di_un_altro_utente(collegato):
    invia(collegato, crea_foto())
    indirizzo = f"/scansione/{Scansione.query.one().id}"
    assert collegato.get(indirizzo).status_code == 200

    crea_utente("giulia@cyclebin.it")
    collegato.get("/logout")
    fai_login(collegato, "giulia@cyclebin.it")
    assert collegato.get(indirizzo).status_code == 404
