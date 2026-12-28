from werkzeug.security import generate_password_hash

from estensioni import db
from models import Domanda, Utente
from servizi.quiz import calcola_xp, conta_corrette, crea_opzioni


def test_calcola_xp():
    assert calcola_xp(0, 3) == 0    # nessuna giusta
    assert calcola_xp(2, 3) == 20   # 10 per risposta
    assert calcola_xp(3, 3) == 35   # tutte giuste: 30 + 5 di premio


def test_conta_corrette():
    giuste = ["Vetro", "Carta", "Carta"]

    assert conta_corrette(["Vetro", "Carta", "Carta"], giuste) == 3
    assert conta_corrette(["Vetro", None, "Carta"], giuste) == 2   # None = domanda saltata
    assert conta_corrette(["Carta", "Vetro", "Vetro"], giuste) == 0


def test_crea_opzioni():
    contenitori = ["Carta", "Carta", "Vetro", "Organico", "Plastica e metalli", "Non riciclabile"]

    opzioni = crea_opzioni("Vetro", contenitori)

    # L'ordine è casuale: controllo solo quello che è sempre vero
    assert len(opzioni) == 4
    assert len(set(opzioni)) == 4   # nessun doppione
    assert "Vetro" in opzioni


def test_superare_una_tappa_sblocca_la_prossima(client):
    utente = Utente(nome="Mario", email="mario@cyclebin.it", comune="Bari",
                    password_hash=generate_password_hash("password123"))
    domande = [Domanda(testo="Domanda", materiale="carta", tappa=1, opzioni=["Sì", "No"],
                       indice_corretta=0, spiegazione="Perché sì.") for _ in range(3)]
    db.session.add_all([utente] + domande)
    db.session.commit()
    client.post("/login", data={"email": "mario@cyclebin.it", "password": "password123"})

    # La tappa 2 è ancora bloccata
    assert client.get("/tappa/2").status_code == 404

    # Tutte sbagliate: resta alla 1. Tutte giuste: passa alla 2
    client.post("/tappa/1", data={f"domanda_{d.id}": "No" for d in domande})
    assert utente.tappa_attuale == 1
    client.post("/tappa/1", data={f"domanda_{d.id}": "Sì" for d in domande})
    assert utente.tappa_attuale == 2
    assert utente.xp == 35
