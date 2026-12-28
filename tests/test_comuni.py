from servizi.comuni import trova_contenitore
from estensioni import db
from models import RegolaComune


def test_trova_il_contenitore_del_comune_giusto(app):
    # Stessa categoria in due comuni, con contenitori diversi:
    # quello di Gioia è inventato apposta, per vedere che la funzione non li confonda
    db.session.add(RegolaComune(comune="Bari", categoria="metalli", contenitore="Plastica e metalli"))
    db.session.add(RegolaComune(comune="Gioia del Colle", categoria="metalli", contenitore="Metalli"))
    db.session.commit()

    assert trova_contenitore("Bari", "metalli") == "Plastica e metalli"
    assert trova_contenitore("Gioia del Colle", "metalli") == "Metalli"


def test_regola_mancante_restituisce_none(app):
    # Ogni test parte da un database vuoto, quindi qui non c'è nessuna regola
    assert trova_contenitore("Bari", "metalli") is None
