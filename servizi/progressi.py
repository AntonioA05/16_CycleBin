# Badge e giorni di fila.
# Le prime due funzioni sono pure (niente database, niente pagine): si testano da sole.
# aggiorna_progressi() è quella che il quiz chiama dopo aver aggiornato gli XP.
from datetime import date, timedelta

from estensioni import db
from models import BadgeOttenuto, RisultatoQuiz
from servizi.regole_gioco import info_livello


def badge_raggiunti(scansioni, giorni_di_fila, quiz_perfetti, xp):
    """Restituisce l'insieme dei codici dei badge che l'utente ha raggiunto."""
    codici = set()
    if scansioni >= 1:
        codici.add("primo_germoglio")
    if scansioni >= 25:
        codici.add("occhio_di_lince")
    if scansioni >= 50:
        codici.add("riciclatore")
    if giorni_di_fila >= 7:
        codici.add("una_settimana")
    if quiz_perfetti >= 10:
        codici.add("mente_brillante")
    if info_livello(xp)[0]["numero"] >= 10:
        codici.add("esperto")
    return codici


def nuovi_giorni_di_fila(giorni_di_fila, ultimo_giorno_attivo, oggi):
    """Restituisce i giorni di fila aggiornati: ieri +1, oggi invariato, altrimenti si riparte da 1."""
    if ultimo_giorno_attivo == oggi:
        return giorni_di_fila
    if ultimo_giorno_attivo == oggi - timedelta(days=1):
        return giorni_di_fila + 1
    return 1


def aggiorna_progressi(utente, oggi=None):
    """Aggiorna i giorni di fila e assegna i badge nuovi. Non fa commit: lo fa chi la chiama.

    Da chiamare DOPO aver aggiornato xp e risultati del quiz.
    Restituisce la lista dei codici dei badge appena ottenuti.
    """
    if oggi is None:
        oggi = date.today()

    utente.giorni_di_fila = nuovi_giorni_di_fila(
        utente.giorni_di_fila, utente.ultimo_giorno_attivo, oggi)
    utente.ultimo_giorno_attivo = oggi

    quiz_perfetti = RisultatoQuiz.query.filter(
        RisultatoQuiz.utente_id == utente.id,
        RisultatoQuiz.totale > 0,
        RisultatoQuiz.corrette == RisultatoQuiz.totale,
    ).count()

    raggiunti = badge_raggiunti(len(utente.scansioni), utente.giorni_di_fila,
                                quiz_perfetti, utente.xp)
    gia_ottenuti = {b.codice_badge for b in utente.badge}

    nuovi = sorted(raggiunti - gia_ottenuti)
    for codice in nuovi:
        db.session.add(BadgeOttenuto(utente_id=utente.id, codice_badge=codice))
    return nuovi
