import click
from werkzeug.security import generate_password_hash

from estensioni import db
from models import Utente, Scansione, BadgeOttenuto, Domanda, RegolaComune
from servizi.dati_comuni import REGOLE_COMUNI
from dati_finti import utente as utente_finto


@click.command("crea-db")
def crea_db():
    """Cancella il database, ricrea le tabelle e inserisce i dati di prova."""
    db.drop_all()
    db.create_all()

    # 1. Utente di prova (stessi dati di dati_finti.py)
    prova = Utente(
        email="prova@cyclebin.it",
        password_hash=generate_password_hash("prova1234"),
        nome=utente_finto["nome"],
        comune="Bari",
        avatar=utente_finto["avatar"],
        xp=utente_finto["xp"],
        giorni_di_fila=utente_finto["giorni_di_fila"],
        tappa_attuale=utente_finto["tappa_attuale"],
        # 92 corrette su 100: il Profilo mostra 92%
        risposte_corrette=utente_finto["risposte_corrette"],
        risposte_totali=100,
        is_admin=False,
    )

    # 2. Utente admin
    admin = Utente(
        email="admin@cyclebin.it",
        password_hash=generate_password_hash("admin1234"),
        nome="Admin",
        comune="Bari",
        is_admin=True,
    )

    db.session.add_all([prova, admin])
    db.session.flush()  # assegna gli id senza chiudere ancora la transazione

    # 3. Scansioni di esempio per l'utente di prova
    scansioni = [
        Scansione(
            utente_id=prova.id,
            percorso_foto="uploads/esempio_bottiglia.jpg",
            oggetto="Bottiglia d'acqua in PET",
            materiale="Plastica",
            categoria="plastica",
            bidone="Plastica",
            spiegazione="Svuotala, schiacciala per il lungo e richiudi il tappo prima di buttarla nella plastica.",
        ),
        Scansione(
            utente_id=prova.id,
            percorso_foto="uploads/esempio_scatola.jpg",
            oggetto="Scatola di pasta in cartoncino",
            materiale="Carta",
            categoria="carta",
            bidone="Carta e cartone",
            spiegazione="Rimuovi eventuali finestrelle in plastica e appiattisci la scatola prima di gettarla nella carta.",
        ),
        Scansione(
            utente_id=prova.id,
            percorso_foto="uploads/esempio_barattolo.jpg",
            oggetto="Barattolo di marmellata",
            materiale="Vetro",
            categoria="vetro",
            bidone="Vetro",
            spiegazione="Svuotalo bene dai residui; il coperchio in metallo va separato dal barattolo.",
        ),
    ]
    db.session.add_all(scansioni)

    # 4. Badge di esempio per l'utente di prova
    badge = [
        BadgeOttenuto(utente_id=prova.id, codice_badge="primo_germoglio"),
        BadgeOttenuto(utente_id=prova.id, codice_badge="occhio_di_lince"),
        BadgeOttenuto(utente_id=prova.id, codice_badge="una_settimana"),
    ]
    db.session.add_all(badge)

    # 5. Domande di esempio per i quiz (alcune legate alle tappe, altre generiche post-foto)
    domande = [
        Domanda(
            testo="Dove va buttato un cartone della pizza molto unto d'olio?",
            materiale="carta",
            opzioni=["Carta e cartone", "Indifferenziato", "Plastica", "Vetro"],
            indice_corretta=1,
            spiegazione="La carta sporca di olio o cibo non si può riciclare: va nell'indifferenziato (o nell'organico solo se espressamente previsto dal comune).",
            tappa=1,
        ),
        Domanda(
            testo="Dove si butta uno scontrino di carta termica?",
            materiale="carta",
            opzioni=["Carta e cartone", "Plastica", "Indifferenziato", "Organico"],
            indice_corretta=2,
            spiegazione="Gli scontrini sono fatti di carta termica con sostanze chimiche che impediscono il riciclo nella carta.",
            tappa=1,
        ),
        Domanda(
            testo="Come conviene buttare una bottiglia di plastica?",
            materiale="plastica",
            opzioni=[
                "Piena d'acqua con il tappo",
                "Schiacciata per il lungo con il tappo avvitato",
                "Tagliata a pezzetti piccoli",
                "Nell'indifferenziato",
            ],
            indice_corretta=1,
            spiegazione="Schiacciandola per il lungo occupa meno spazio e con il tappo avvitato non si disperde il tappo nell'ambiente.",
            tappa=2,
        ),
        Domanda(
            testo="Dove va un bicchiere di cristallo rotto?",
            materiale="vetro",
            opzioni=["Vetro", "Plastica", "Indifferenziato", "Metalli"],
            indice_corretta=2,
            spiegazione="Il cristallo contiene piombo e fonde a temperature diverse dal vetro comune, quindi rovina il riciclo del vetro.",
            tappa=3,
        ),
        Domanda(
            testo="I fondi di caffè dove si conferiscono?",
            materiale="organico",
            opzioni=["Indifferenziato", "Organico", "Carta e cartone", "Plastica"],
            indice_corretta=1,
            spiegazione="I fondi di caffè sono completamente biodegradabili e ottimi per il compostaggio.",
            tappa=4,
        ),
        Domanda(
            testo="Un tubetto di dentifricio finito va gettato in:",
            materiale="plastica",
            opzioni=["Plastica", "Vetro", "Organico", "Carta e cartone"],
            indice_corretta=0,
            spiegazione="I tubetti di dentifricio in plastica (se svuotati bene) si conferiscono negli imballaggi in plastica.",
            tappa=None,
        ),
    ]
    db.session.add_all(domande)

    # 6. Regole dei comuni: una riga per ogni coppia comune + categoria
    for comune, regole in REGOLE_COMUNI.items():
        for categoria, contenitore in regole.items():
            db.session.add(RegolaComune(
                comune=comune,
                categoria=categoria,
                contenitore=contenitore,
            ))

    db.session.commit()
    click.echo("Database creato e popolato con successo!")