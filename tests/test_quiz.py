from servizi.quiz import calcola_xp, conta_corrette, crea_opzioni


def test_calcola_xp():
    assert calcola_xp(0, 3) == 0    # nessuna giusta
    assert calcola_xp(2, 3) == 20   # 10 per risposta
    assert calcola_xp(3, 3) == 35   # tutte giuste: 30 + 5 di premio


def test_conta_corrette():
    giuste = ["Vetro", "Carta", "Carta"]

    assert conta_corrette(["Vetro", "Carta", "Carta"], giuste) == 3
    assert conta_corrette(["Vetro", None, "Carta"], giuste) == 2   # None = domanda saltata
    assert conta_corrette(["Carta", "Vetro", "Vetro"], giuste) == 0


def test_crea_opzioni():
    contenitori = ["Carta", "Carta", "Vetro", "Organico", "Plastica e metalli", "Non riciclabile"]

    opzioni = crea_opzioni("Vetro", contenitori)

    # L'ordine è casuale: controllo solo quello che è sempre vero
    assert len(opzioni) == 4
    assert len(set(opzioni)) == 4   # nessun doppione
    assert "Vetro" in opzioni
