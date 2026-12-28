# Quiz: scelta delle domande, correzione e punti
import random

from models import Domanda

XP_RISPOSTA_GIUSTA = 10
XP_QUIZ_PERFETTO = 5


def calcola_xp(corrette, totale):
    """XP guadagnati: 10 per ogni risposta giusta, 5 in più se sono tutte giuste."""
    xp = corrette * XP_RISPOSTA_GIUSTA
    if corrette == totale:
        xp = xp + XP_QUIZ_PERFETTO
    return xp


def conta_corrette(risposte, giuste):
    """Conta quante risposte dell'utente sono uguali a quelle giuste."""
    corrette = 0
    for risposta, giusta in zip(risposte, giuste):  # zip accoppia le due liste
        if risposta == giusta:
            corrette = corrette + 1
    return corrette


def crea_opzioni(giusta, contenitori):
    """Crea 4 opzioni in ordine casuale: quella giusta e 3 sbagliate."""
    sbagliate = [c for c in set(contenitori) if c != giusta]  # set toglie i doppioni
    opzioni = random.sample(sbagliate, 3) + [giusta]
    random.shuffle(opzioni)
    return opzioni


def scegli_domande(categoria, quante):
    """Sceglie domande a caso sulla categoria; se non bastano, completa con le altre."""
    domande = Domanda.query.filter_by(attiva=True).all()
    stesse = [d for d in domande if d.materiale == categoria]
    altre = [d for d in domande if d.materiale != categoria]
    random.shuffle(stesse)
    random.shuffle(altre)
    return (stesse + altre)[:quante]


def domande_della_tappa(numero):
    """Domande fisse di una tappa del percorso, decise da noi in comandi.py."""
    return Domanda.query.filter_by(tappa=numero, attiva=True).all()


def mescola_opzioni(domande):
    """Prepara le domande per la pagina, con le opzioni in ordine casuale e senza la soluzione."""
    return [{"id": d.id, "testo": d.testo, "opzioni": random.sample(d.opzioni, len(d.opzioni))}
            for d in domande]
