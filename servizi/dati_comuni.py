# Regole della raccolta differenziata nei comuni supportati: categoria -> contenitore
# Verificate su fonti ufficiali il 21/12/2026:
#   Bari (AMIU Puglia): https://amiupuglia.it/dove-lo-butto/
#   Gioia del Colle (Navita): https://www.navita.it/wp-content/uploads/2024/10/Gioia-del-Colle-dizionario-dei-rifiuti.pdf
# Le categorie sono quelle di Riconoscimento in ai_service.py

REGOLE_COMUNI = {
    "Bari": {
        "organico": "Organico",
        "carta": "Carta",
        "bicchieri_carta": "Carta",
        "cartoni_bevande": "Carta",
        "plastica": "Plastica e metalli",
        "vetro": "Vetro",
        "metalli": "Plastica e metalli",
        "indifferenziato": "Non riciclabile",
        "raee": "Centro di raccolta",
        "pile": "Contenitore pile",
        "farmaci": "Contenitore farmaci",
    },
    "Gioia del Colle": {
        "organico": "Organico",
        "carta": "Carta",
        "bicchieri_carta": "Carta",  # scelta nostra: le fonti la escludono solo se restano avanzi
        "cartoni_bevande": "Carta",
        "plastica": "Plastica e metalli",
        "vetro": "Vetro",
        "metalli": "Plastica e metalli",
        "indifferenziato": "Indifferenziato",
        "raee": "Centro di raccolta",
        "pile": "Contenitore pile",
        "farmaci": "Contenitore farmaci",
    },
}
