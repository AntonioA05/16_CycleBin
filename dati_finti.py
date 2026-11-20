# Dati finti per provare le pagine finché non c'è il database.
# I NOMI dei campi sono il "contratto": il database dovrà usare gli stessi.

utente = {
    "nome": "Luca",
    "avatar": "img/avatar/predefinito.png",
    "livello": 12,
    "nome_livello": "Il Giardiniere",
    "xp": 1300,
    "xp_prossimo_livello": 1500,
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

# Tappe del percorso: uguali per tutti gli utenti
tappe = [
    {"numero": 1, "nome": "Carta",    "invito": "Scopri dove va la carta"},
    {"numero": 2, "nome": "Plastica", "invito": "Scopri dove va la plastica"},
    {"numero": 3, "nome": "Vetro",    "invito": "Scopri dove va il vetro"},
    {"numero": 4, "nome": "Organico", "invito": "Scopri dove va l'organico"},
    {"numero": 5, "nome": "Riciclo",  "invito": "Metti alla prova tutto ciò che sai"},
    {"numero": 6, "nome": "Carta",    "invito": "Scopri dove va la carta"},
    {"numero": 7, "nome": "Plastica", "invito": "Scopri dove va la plastica"},

]