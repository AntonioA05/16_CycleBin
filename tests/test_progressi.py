from datetime import date

from estensioni import db
from models import Utente, Scansione, RisultatoQuiz
from servizi.progressi import badge_raggiunti, nuovi_giorni_di_fila, aggiorna_progressi


def test_badge_raggiunti_soglie():
    assert badge_raggiunti(0, 0, 0, 0) == set()
    assert badge_raggiunti(1, 0, 0, 0) == {"primo_germoglio"}
    assert "occhio_di_lince" not in badge_raggiunti(24, 0, 0, 0)
    assert "occhio_di_lince" in badge_raggiunti(25, 0, 0, 0)
    assert "riciclatore" in badge_raggiunti(50, 0, 0, 0)
    assert "una_settimana" not in badge_raggiunti(0, 6, 0, 0)
    assert "una_settimana" in badge_raggiunti(0, 7, 0, 0)
    assert "mente_brillante" not in badge_raggiunti(0, 0, 9, 0)
    assert "mente_brillante" in badge_raggiunti(0, 0, 10, 0)
    assert "esperto" not in badge_raggiunti(0, 0, 0, 889)
    assert "esperto" in badge_raggiunti(0, 0, 0, 890)


def test_giorni_di_fila():
    oggi = date(2026, 12, 29)
    assert nuovi_giorni_di_fila(3, date(2026, 12, 29), oggi) == 3   # oggi: invariato
    assert nuovi_giorni_di_fila(3, date(2026, 12, 28), oggi) == 4   # ieri: +1
    assert nuovi_giorni_di_fila(3, date(2026, 12, 20), oggi) == 1   # prima: da capo
    assert nuovi_giorni_di_fila(0, None, oggi) == 1                 # mai attivo


def nuovo_utente():
    utente = Utente(email="p@cyclebin.it", password_hash="x", nome="P", comune="Bari")
    db.session.add(utente)
    db.session.commit()
    return utente


def test_aggiorna_progressi_assegna_badge_una_volta_sola(app):
    utente = nuovo_utente()
    db.session.add(Scansione(utente_id=utente.id, percorso_foto="uploads/a.jpg",
                             oggetto="Bottiglia", materiale="plastica", categoria="plastica",
                             bidone="Plastica", spiegazione="ok"))
    db.session.commit()

    assert aggiorna_progressi(utente, date(2026, 12, 29)) == ["primo_germoglio"]
    db.session.commit()
    assert utente.giorni_di_fila == 1

    assert aggiorna_progressi(utente, date(2026, 12, 30)) == []   # già ottenuto
    db.session.commit()
    assert utente.giorni_di_fila == 2
    assert len(utente.badge) == 1


def test_quiz_perfetti_contano_solo_quelli_senza_errori(app):
    utente = nuovo_utente()
    for corrette in [3] * 10 + [2]:
        db.session.add(RisultatoQuiz(utente_id=utente.id, corrette=corrette, totale=3))
    db.session.commit()

    assert "mente_brillante" in aggiorna_progressi(utente, date(2026, 12, 29))
