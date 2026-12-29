from servizi.comuni import trova_contenitore
from estensioni import db
from models import RegolaComune


def test_trova_il_contenitore_del_comune_giusto(app):
    # Il contenitore di Gioia è inventato, per distinguere i due comuni
    db.session.add(RegolaComune(comune="Bari", categoria="metalli", contenitore="Plastica e metalli"))
    db.session.add(RegolaComune(comune="Gioia del Colle", categoria="metalli", contenitore="Metalli"))
    db.session.commit()

    assert trova_contenitore("Bari", "metalli") == "Plastica e metalli"
    assert trova_contenitore("Gioia del Colle", "metalli") == "Metalli"


def test_regola_mancante_restituisce_none(app):
    assert trova_contenitore("Bari", "metalli") is None
