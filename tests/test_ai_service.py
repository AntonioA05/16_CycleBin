from servizi.ai_service import riconosci_rifiuto


# "app" è la fixture di conftest.py: crea un'app di prova con l'IA finta sempre accesa,
# quindi questo test non chiama mai Gemini, qualunque cosa ci sia nel .env
def test_ia_finta_restituisce_un_riconoscimento(app):
    # 1-2. Preparo ed eseguo: vanno bene byte qualsiasi, l'IA finta non guarda la foto
    risultato = riconosci_rifiuto(b"foto finta", "image/jpeg")

    # 3. Controllo
    assert risultato.e_un_rifiuto is True
    assert risultato.categoria == "plastica"
