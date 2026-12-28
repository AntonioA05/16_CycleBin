# Regole dei comuni: dalla categoria riconosciuta dall'IA al contenitore giusto
from models import RegolaComune


def trova_contenitore(comune, categoria):
    """Restituisce il nome del contenitore, oppure None se la regola non c'è."""
    regola = RegolaComune.query.filter_by(comune=comune, categoria=categoria).first()

    if regola is None:
        return None
    return regola.contenitore
