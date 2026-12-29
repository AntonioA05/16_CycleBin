# Regole del gioco: uguali per tutti gli utenti, le decidiamo noi.
# NON vanno nel database: per ogni utente salviamo solo i suoi XP totali,
# e da quelli ricaviamo livello, nome e barra.
# Nomi e soglie sono PROVVISORI.e

# xp_minimi = XP TOTALI che servono per essere a quel livello (non il costo del singolo livello).
# La lista deve essere ordinata con xp_minimi crescenti.
LIVELLI = [
    {"numero": 1,  "nome": "Il Seme",                "xp_minimi": 0},
    {"numero": 2,  "nome": "Il Germoglio",           "xp_minimi": 50},
    {"numero": 3,  "nome": "La Piantina",            "xp_minimi": 120},
    {"numero": 4,  "nome": "Il Bocciolo",            "xp_minimi": 200},
    {"numero": 5,  "nome": "Il Raccoglitore",        "xp_minimi": 290},
    {"numero": 6,  "nome": "Lo Smistatore",          "xp_minimi": 390},
    {"numero": 7,  "nome": "Il Custode del Bidone",  "xp_minimi": 500},
    {"numero": 8,  "nome": "L'Esploratore",          "xp_minimi": 620},
    {"numero": 9,  "nome": "Il Compostatore",        "xp_minimi": 750},
    {"numero": 10, "nome": "Il Riciclatore",         "xp_minimi": 890},
    {"numero": 11, "nome": "Il Guardiano Verde",     "xp_minimi": 1000},
    {"numero": 12, "nome": "Il Giardiniere",         "xp_minimi": 1100},
    {"numero": 13, "nome": "Il Botanico",            "xp_minimi": 1500},
    {"numero": 14, "nome": "Il Maestro del Riciclo", "xp_minimi": 1800},
    {"numero": 15, "nome": "La Leggenda Verde",      "xp_minimi": 2200},
]

#Tappe del percorso, uguali per tutti gli utenti 
TAPPE = [
    {"numero": 1, "nome": "Carta",    "invito": "Scopri dove va la carta"},
    {"numero": 2, "nome": "Plastica", "invito": "Scopri dove va la plastica"},
    {"numero": 3, "nome": "Vetro",    "invito": "Scopri dove va il vetro"},
    {"numero": 4, "nome": "Organico", "invito": "Scopri dove va l'organico"},
    {"numero": 5, "nome": "Casi speciali",   "invito": "Pile, farmaci ed elettronica"},
    {"numero": 6, "nome": "Vero o falso",    "invito": "Ci casca quasi chiunque"},
    {"numero": 7, "nome": "Trova l'intruso", "invito": "Uno solo è fuori posto"},
    {"numero": 8, "nome": "Sfida finale",    "invito": "Metti alla prova tutto ciò che sai"},
]

def info_livello(xp):
    """Dagli XP totali ricava il livello attuale e il prossimo (None se è l'ultimo)."""
    indice = 0
    for i in range(len(LIVELLI)):
        livello = LIVELLI[i]
        if xp >= livello["xp_minimi"]:
            indice = i

    attuale = LIVELLI[indice]
    if indice + 1 < len(LIVELLI):
        prossimo = LIVELLI[indice + 1]
    else:
        prossimo = None
    return attuale, prossimo

# Catalogo dei badge: la chiave è il codice salvato nel database (BadgeOttenuto.codice_badge)
BADGE = {
    "primo_germoglio": {
        "nome": "Primo germoglio",
        "descrizione": "Primo oggetto",
        "icona": "leaf",
        "colore": "verde",
    },
    "occhio_di_lince": {
        "nome": "Occhio di lince",
        "descrizione": "25 scansioni",
        "icona": "eye",
        "colore": "blu",
    },
    "una_settimana": {
        "nome": "Una settimana!",
        "descrizione": "7 giorni di fila",
        "icona": "trophy",
        "colore": "giallo",
    },
    "mente_brillante": {
        "nome": "Mente brillante",
        "descrizione": "10 quiz perfetti",
        "icona": "lightbulb",
        "colore": "arancio",
    },
    "riciclatore": {
        "nome": "Riciclatore",
        "descrizione": "50 scansioni",
        "icona": "recycle",
        "colore": "rosso",
    },
    "esperto": {
        "nome": "Esperto",
        "descrizione": "Livello 10",
        "icona": "star",
        "colore": "viola",
    },
}