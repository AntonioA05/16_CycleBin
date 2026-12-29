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
    buffer = io.BytesIO()
    Image.new("RGB", (50, 50), "green").save(buffer, "JPEG")
    return buffer.getvalue()


def invia(client, dati):
    """Invia un file dalla pagina Foto e segue i redirect fino alla pagina finale."""
    # Come nel browser: il campo della galleria è vuoto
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
    for categoria, contenitore in [("plastica", "Plastica e metalli"), ("vetro", "Vetro"),
                                   ("carta", "Carta"), ("organico", "Organico")]:
        db.session.add(RegolaComune(comune="Bari", categoria=categoria, contenitore=contenitore))
    crea_utente("mario@cyclebin.it")
    fai_login(client, "mario@cyclebin.it")
    return client


def test_foto_riconosciuta_viene_salvata(collegato, tmp_path):
    pagina = invia(collegato, crea_foto())

    assert "Dove lo butteresti?" in pagina

    scansione = Scansione.query.one()
    assert scansione.utente.email == "mario@cyclebin.it"
    assert scansione.categoria == "plastica"
    assert scansione.bidone == "Plastica e metalli"

    assert ["uploads/" + nome for nome in os.listdir(tmp_path)] == [scansione.percorso_foto]


def test_non_si_vede_la_scansione_di_un_altro_utente(collegato):
    invia(collegato, crea_foto())
    indirizzo = f"/scansione/{Scansione.query.one().id}"
    assert collegato.get(indirizzo).status_code == 200

    crea_utente("giulia@cyclebin.it")
    collegato.get("/logout")
    fai_login(collegato, "giulia@cyclebin.it")
    assert collegato.get(indirizzo).status_code == 404


def test_il_quiz_da_xp_una_volta_sola(collegato):
    invia(collegato, crea_foto())
    scansione = Scansione.query.one()

    for _ in range(2):  # la seconda volta non deve dare altri XP
        collegato.post(f"/quiz/{scansione.id}", data={"contenitore": "Plastica e metalli"})

    assert scansione.utente.xp == 15  # una sola domanda, giusta: 10 + 5


def test_elimina_account_cancella_anche_scansioni_e_foto(collegato, tmp_path):
    invia(collegato, crea_foto())

    collegato.post("/elimina-account", data={"password": "sbagliata"})
    assert Utente.query.count() == 1

    collegato.post("/elimina-account", data={"password": "password123"})
    assert Utente.query.count() == 0
    assert Scansione.query.count() == 0
    assert os.listdir(tmp_path) == []
