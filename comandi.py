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

    # 5. Domande per i quiz: 3 per ognuna delle 8 tappe.
    # materiale usa i codici: carta, plastica, vetro, organico, metalli, raee, pile.
    # Le stesse domande si usano anche dopo la foto (scelte per materiale).
    righe = [
        (1, 'carta', 'Dove va la parte unta di un cartone della pizza?', ['Carta e cartone', 'Organico', 'Plastica', 'Indifferenziato'], 1,
         "La parte sporca di olio e cibo non si ricicla come carta: va nell'organico. La parte pulita va nella carta."),
        (1, 'carta', 'Dove si butta uno scontrino di carta termica?', ['Carta e cartone', 'Plastica', 'Indifferenziato', 'Organico'], 2,
         'Lo scontrino è di carta termica, trattata con sostanze chimiche che impediscono il riciclo.'),
        (1, 'carta', 'Come si butta una scatola di cartone per scarpe?', ['Appiattita, nella carta', "Intera, nell'indifferenziato", 'Nella plastica', "Nell'organico"], 0,
         'Il cartone pulito si ricicla: appiattiscila per occupare meno spazio nel contenitore.'),
        (2, 'plastica', 'Come conviene buttare una bottiglia di plastica?', ["Piena d'acqua con il tappo", 'Schiacciata per il lungo con il tappo avvitato', 'Tagliata a pezzetti piccoli', "Nell'indifferenziato"], 1,
         "Schiacciata occupa meno spazio, e con il tappo avvitato questo non si disperde nell'ambiente."),
        (2, 'plastica', 'Dove va una vaschetta di polistirolo pulita per alimenti?', ['Plastica', 'Indifferenziato', 'Carta e cartone', 'Vetro'], 0,
         'Il polistirolo da imballaggio rientra negli imballaggi in plastica.'),
        (2, 'plastica', 'Un tubetto di dentifricio finito va gettato in:', ['Plastica', 'Vetro', 'Organico', 'Carta e cartone'], 0,
         'I tubetti, se svuotati bene, si conferiscono con gli imballaggi in plastica.'),
        (3, 'vetro', 'Dove va un bicchiere di cristallo rotto?', ['Vetro', 'Plastica', 'Indifferenziato', 'Metalli'], 2,
         'Il cristallo contiene piombo e fonde a temperature diverse dal vetro comune, quindi rovina il riciclo.'),
        (3, 'vetro', 'Cosa fai con il tappo di metallo di un barattolo di vetro?', ['Lo lasci sul barattolo', 'Lo separi dal barattolo', "Lo butti nell'organico", 'Lo butti con il vetro'], 1,
         'Vetro e metallo si riciclano separatamente: il tappo va tolto e conferito con i metalli.'),
        (3, 'vetro', 'Dove va uno specchio rotto?', ['Vetro', 'Indifferenziato', 'Plastica', 'Metalli'], 1,
         'Lo specchio ha un rivestimento metallico: non è vetro da imballaggio e non va nella raccolta del vetro.'),
        (4, 'organico', 'I fondi di caffè dove si conferiscono?', ['Indifferenziato', 'Organico', 'Carta e cartone', 'Plastica'], 1,
         'I fondi di caffè sono biodegradabili e ottimi per il compostaggio.'),
        (4, 'organico', "Dove vanno i gusci d'uovo?", ['Vetro', 'Carta e cartone', 'Organico', 'Indifferenziato'], 2,
         "I gusci d'uovo sono un rifiuto organico e si trasformano in compost."),
        (4, 'organico', "In quale sacchetto si conferisce l'organico?", ['In un sacchetto di plastica normale', 'In un sacchetto compostabile o di carta', 'In una scatola di polistirolo', 'Sciolto, senza sacchetto'], 1,
         'La plastica normale non si degrada e rovina il compost: servono sacchetti compostabili o di carta.'),
        (5, 'metalli', 'Dove va una lattina di alluminio vuota?', ['Vetro', 'Carta e cartone', 'Metalli', 'Organico'], 2,
         "L'alluminio è un metallo e si ricicla quasi all'infinito."),
        (5, 'pile', 'Dove si porta una pila esaurita?', ['Indifferenziato', 'Organico', 'Nei punti di raccolta (negozi o centro di raccolta)', 'Metalli'], 2,
         'Le pile contengono sostanze inquinanti: vanno consegnate ai punti di raccolta, mai nei bidoni di casa.'),
        (5, 'raee', 'Dove si porta un vecchio cellulare?', ['Indifferenziato', 'Plastica', 'Centro di raccolta o negozio che lo ritira', 'Metalli'], 2,
         'Gli apparecchi elettronici (RAEE) contengono materiali preziosi e inquinanti: hanno una raccolta a parte.'),
        (6, 'carta', 'Dove va un tovagliolo di carta sporco di cibo?', ['Carta e cartone', 'Organico', 'Plastica', 'Vetro'], 1,
         "La carta sporca di cibo non si ricicla come carta e va nell'organico."),
        (6, 'carta', 'Quale di queste carte NON va nella raccolta della carta?', ['Un giornale', 'Una scatola dei cereali', 'Carta da regalo con glitter e plastica', 'Un libro vecchio'], 2,
         "La carta con glitter o plastica non si ricicla e va nell'indifferenziato."),
        (6, 'carta', 'Dove va una vecchia fotografia stampata su carta fotografica?', ['Carta e cartone', 'Indifferenziato', 'Plastica', 'Organico'], 1,
         'La carta fotografica ha un rivestimento chimico che impedisce il riciclo.'),
        (7, 'plastica', 'Come butti una vaschetta di plastica sporca di sugo?', ["Nell'indifferenziato perché è sporca", 'Svuotata dai residui, nella plastica', "Nell'organico con il cibo", 'Nel vetro'], 1,
         'Basta svuotarla bene dai residui: resta un imballaggio in plastica.'),
        (7, 'plastica', 'Dove va la busta vuota delle patatine?', ['Carta e cartone', 'Plastica', 'Indifferenziato', 'Metalli'], 1,
         'È un imballaggio in materiale plastico e va nella raccolta della plastica.'),
        (7, 'plastica', 'Dove va una penna a sfera finita?', ['Plastica', 'Indifferenziato', 'Metalli', 'Carta e cartone'], 1,
         "La penna non è un imballaggio ed è fatta di materiali misti: va nell'indifferenziato."),
        (8, 'vetro', 'Dove va un piatto di ceramica rotto?', ['Vetro', 'Indifferenziato', 'Plastica', 'Metalli'], 1,
         'La ceramica fonde a temperature più alte del vetro e rovina il riciclo.'),
        (8, 'vetro', 'Dove va una pirofila di vetro temprato (Pyrex) rotta?', ['Vetro', 'Indifferenziato', 'Plastica', 'Carta e cartone'], 1,
         'Il vetro da forno resiste a temperature molto alte: non si ricicla con il vetro degli imballaggi.'),
        (8, 'vetro', 'Quale di questi oggetti va nella raccolta del vetro?', ['Una lampadina', 'Un bicchiere di cristallo', 'Una bottiglia di birra', 'Uno specchio'], 2,
         'Solo bottiglie e vasetti vanno nel vetro: gli altri oggetti rovinano il riciclo.'),
    ]
    domande = [
        Domanda(tappa=t, materiale=m, testo=testo, opzioni=opzioni,
                indice_corretta=giusta, spiegazione=spiegazione)
        for t, m, testo, opzioni, giusta, spiegazione in righe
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