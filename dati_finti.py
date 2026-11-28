# Dati finti per provare le pagine finché non c'è il database.
# I NOMI dei campi sono il "contratto": il database dovrà usare gli stessi.

utente = {
    "nome": "Luca",
    "avatar": "img/avatar/predefinito.png",
    "xp": 1300,
    "iscritto_da": "settembre",
    "giorni_di_fila": 3,
    "oggetti_riconosciuti": 48,
    "risposte_corrette": 92,
    "tappa_attuale": 3,
}

missione = {
    "titolo": "Scansiona 3 oggetti",
    "fatti": 0,
    "obiettivo": 3,
}

# Badge già ottenuti dall'utente
badge_ottenuti = [
    {"nome": "Primo germoglio", "descrizione": "Primo oggetto",    "icona": "leaf",      "colore": "verde"},
    {"nome": "Occhio di lince", "descrizione": "25 scansioni",     "icona": "eye",       "colore": "blu"},
    {"nome": "Una settimana!",  "descrizione": "7 giorni di fila", "icona": "trophy",    "colore": "giallo"},
        {"nome": "Mente brillante", "descrizione": "10 quiz perfetti", "icona": "lightbulb", "colore": "arancio"},
    {"nome": "Riciclatore",     "descrizione": "50 scansioni",     "icona": "recycle",   "colore": "rosso"},
     {"nome": "Esperto",         "descrizione": "Livello 10",       "icona": "star",      "colore": "viola"},
]

