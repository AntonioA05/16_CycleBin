# CycleBin

CycleBin è un'app web che insegna la raccolta differenziata giocando. L'utente fotografa un oggetto, l'intelligenza artificiale (Gemini) dice in quale bidone va, poi un breve quiz mette alla prova quello che ha imparato. Si guadagnano XP, si sale di livello, si ottengono badge e si sbloccano le tappe di un percorso.

Progetto del corso di Ingegneria del Software, Gruppo 16. Le regole di raccolta sono pensate per **Bari** e **Gioia del Colle**.

## Funzionalità

- **Account**: registrazione, accesso, uscita, impostazioni (nome, comune, password).
- **Riconoscimento da foto**: foto dalla fotocamera o dalla galleria, riconoscimento con Gemini, pagina con oggetto, materiale, bidone e spiegazione.
- **Quiz dopo la foto**: 3 domande, 10 XP per ogni risposta giusta e 5 in più se sono tutte giuste.
- **Tappe**: 8 tappe con 3 domande ciascuna. Con almeno 2 risposte giuste su 3 si sblocca la successiva.
- **Progressi**: XP, livelli, giorni di fila e badge, visibili nel Profilo.
- **Pagina admin**: elenco degli utenti, solo per gli amministratori.

## Requisiti

- Python 3.12 o successivo
- Git
- Una chiave Gemini, solo per provare il riconoscimento vero (vedi più sotto)

Il database è SQLite, già incluso in Python: non serve installare nessun server.

## Installazione

Dalla cartella in cui vuoi tenere il progetto (comandi per Windows PowerShell):

```powershell
git clone https://github.com/AntonioA05/Progetto_Software_Eng.git
cd Progetto_Software_Eng
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Su macOS e Linux l'ambiente virtuale si attiva con `source .venv/bin/activate`.

## Configurazione: il file `.env`

I segreti stanno nel file `.env`, che **non va mai caricato su GitHub** (è già nel `.gitignore`). Si parte dal modello `.env.example`:

```powershell
Copy-Item .env.example .env
```

Poi si compilano i valori:

| Variabile | Cosa contiene |
|---|---|
| `SECRET_KEY` | Una stringa casuale lunga, usata da Flask per firmare la sessione di accesso |
| `GEMINI_API_KEY` | La chiave presa da Google AI Studio. Serve solo con l'IA vera |
| `GEMINI_MODELLO` | Il nome del modello Gemini da usare |
| `USA_IA_FINTA` | Con `1` l'app non chiama Gemini e usa un risultato fisso |

Per generare una `SECRET_KEY`:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Per sviluppare e per i test lascia `GEMINI_API_KEY` vuota e `USA_IA_FINTA=1`: il riconoscimento risponde sempre con lo stesso risultato (una bottiglia d'acqua in plastica) e non consuma chiamate. Per usare Gemini davvero imposta `USA_IA_FINTA=0` e compila chiave e modello. La chiave non va mai scritta nel codice né condivisa in chat.

## Creare il database

```powershell
flask crea-db
```

Il comando **cancella il database, lo ricrea e inserisce i dati di prova**. Va lanciato la prima volta, quando cambia la struttura delle tabelle e quando si vogliono ripristinare i dati di prova. Il database è il file `instance/cyclebin.db`.

Ogni computer ha il proprio database: gli utenti registrati su un computer non compaiono su un altro.

Dati di prova inseriti:

| Utente | Email | Password |
|---|---|---|
| Utente di prova | `prova@cyclebin.it` | `prova1234` |
| Amministratore | `admin@cyclebin.it` | `admin1234` |

Sono password valide solo in locale. Vengono inseriti anche 3 scansioni e 3 badge per l'utente di prova e 24 domande.

## Avvio

```powershell
flask run --debug --host=0.0.0.0 --port=5001
```

Poi apri <http://localhost:5001>. Con `--host=0.0.0.0` l'app è raggiungibile anche dal telefono, se è collegato alla stessa rete Wi-Fi, all'indirizzo `http://<indirizzo-del-computer>:5001`.

Per fermarla: **Ctrl+C**.
## Avvio con Docker

In alternativa all'installazione manuale si può usare Docker: serve solo [Docker Desktop](https://www.docker.com/products/docker-desktop/), senza installare Python né le librerie.

1. Crea il file `.env` come descritto sopra (`Copy-Item .env.example .env`) e compila `SECRET_KEY`.
2. Dalla cartella del progetto lancia:

```powershell
docker compose up --build
```

3. Apri <http://localhost:5001>.

Al primo avvio il database viene creato con i dati di prova. Agli avvii successivi si riusa quello esistente, senza cancellarlo. Database e foto caricate restano nelle cartelle `instance/` e `static/uploads/` del computer, quindi non si perdono quando il container viene fermato o ricreato.

| Comando | Cosa fa |
|---|---|
| `docker compose up --build` | Costruisce l'immagine e avvia l'app |
| `docker compose up -d` | Avvia l'app in background |
| `docker compose logs -f cyclebin` | Mostra i messaggi dell'app in tempo reale |
| `docker compose down` | Ferma e rimuove il container (database e foto restano) |

Per riportare il database ai dati di prova: ferma l'app, cancella il file `instance/cyclebin.db` e riavvia.

Nel container l'app gira con il server di sviluppo di Flask: va bene per la demo e per la consegna, non per un uso in produzione.
## Test

```powershell
pytest
```

I test usano un database in memoria e l'IA finta, quindi non toccano `instance/cyclebin.db` e non consumano chiamate a Gemini.

## Struttura del progetto

```
Progetto_Software_Eng/
├── app.py              create_app(): costruisce l'app e registra le parti
├── estensioni.py       db e login_manager, creati qui per evitare import circolari
├── models.py           le tabelle del database
├── comandi.py          il comando flask crea-db
├── regole_gioco.py     livelli, tappe e catalogo dei badge
├── progressi.py        badge e giorni di fila
├── ai_service.py       l'unico punto in cui si parla con Gemini
├── comuni.py           elenco dei comuni
├── dati_finti.py       dati di esempio usati da crea-db
├── parti/              le route, divise per argomento (Blueprint)
├── templates/          le pagine HTML
├── static/             CSS, immagini, JavaScript e foto caricate
├── instance/           il database (non va su Git)
├── tests/              i test automatici
├── Dockerfile          come si costruisce l'immagine Docker
├── docker-compose.yml  come si avvia l'app con Docker
└── .dockerignore       file che Docker non deve copiare nell'immagine

## Database

Cinque tabelle: `Utente`, `Scansione`, `RisultatoQuiz`, `BadgeOttenuto` e `Domanda`. Livelli, tappe e catalogo dei badge non stanno nel database ma in `regole_gioco.py`: per ogni utente si salvano solo gli XP, da cui si ricavano livello e barra.

Lo schema E-R è nel file `Database_CycleBin_ER.pdf`.

## Regole di sviluppo

- Calcoli e controlli (punti, livelli, validazione) stanno in funzioni pure, mai dentro le route: così si testano facilmente.
- L'IA è chiusa in una sola funzione, `riconosci_rifiuto()` in `ai_service.py`.
- Niente percorsi assoluti né segreti nel codice: chiavi in `.env`, database in `instance/`, foto in `static/uploads/`.
- Si lavora su un branch personale e si porta il lavoro su `main` con una Pull Request, controllata da almeno un altro membro. Su `main` non si fa push diretto.
- Prima di ogni push si lancia `pytest`.
- Non vanno mai su Git: `.env`, `instance/`, `static/uploads/` (tranne `.gitkeep`) e `.venv/`.

## Problemi comuni

| Errore | Cosa fare |
|---|---|
| `ModuleNotFoundError` | Controlla che l'ambiente virtuale sia attivo (`(.venv)` all'inizio della riga) e lancia `pip install -r requirements.txt` |
| `No such table` | Lancia `flask crea-db` |
| Il riconoscimento della foto non funziona | Controlla `.env`: con `USA_IA_FINTA=0` servono `GEMINI_API_KEY` e `GEMINI_MODELLO` |
| `No module named 'app'` con `pytest` | Esegui il comando dalla cartella principale, dove c'è `pytest.ini` |
