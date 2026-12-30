# Immagine di base: Python, nella stessa versione usata per sviluppare
FROM python:3.14-slim

# Cartella di lavoro dentro il container
WORKDIR /app

# Prima solo requirements.txt: così, se il codice cambia ma le librerie no,
# Docker riusa il layer già costruito e la build è molto più veloce
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Poi tutto il resto del progetto (esclusi i file elencati in .dockerignore)
COPY . .

EXPOSE 5001

# Al primo avvio il database non esiste: si crea con i dati di prova.
# Agli avvii successivi si riusa quello nel volume, senza cancellarlo.
CMD ["sh", "-c", "[ -f instance/cyclebin.db ] || flask crea-db; flask run --host=0.0.0.0 --port=5001"]