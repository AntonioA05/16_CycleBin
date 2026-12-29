from servizi.ai_service import riconosci_rifiuto


def test_ia_finta_restituisce_un_riconoscimento(app):
    risultato = riconosci_rifiuto(b"foto finta", "image/jpeg")

    assert risultato.e_un_rifiuto is True
    assert risultato.categoria == "plastica"
