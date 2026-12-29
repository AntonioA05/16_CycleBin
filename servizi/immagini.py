# Foto: controllo e riduzione prima del riconoscimento, poi salvataggio su disco
import io
import os
import uuid

from PIL import Image, ImageOps

FORMATI_AMMESSI = ["JPEG", "MPO", "PNG", "WEBP"]  # MPO = JPEG di alcuni telefoni
LATO_MASSIMO = 1024


def prepara_immagine(dati):
    """Controlla la foto e la restituisce come JPEG raddrizzato e rimpicciolito.
    Solleva ValueError se non è un'immagine o il formato non è ammesso."""

    try:
        immagine = Image.open(io.BytesIO(dati))
        immagine.load()
    except (OSError, Image.DecompressionBombError):  # rovinato o troppo grande
        raise ValueError("Il file non è un'immagine valida.")

    if immagine.format not in FORMATI_AMMESSI:
        raise ValueError("Formato non supportato: usa una foto JPEG, PNG o WEBP.")

    immagine = ImageOps.exif_transpose(immagine)
    immagine = immagine.convert("RGB")
    immagine.thumbnail((LATO_MASSIMO, LATO_MASSIMO))

    uscita = io.BytesIO()
    immagine.save(uscita, "JPEG", quality=85)
    return uscita.getvalue()


def salva_foto(dati, cartella):
    """Salva la foto nella cartella con un nome casuale e restituisce il nome."""
    nome = uuid.uuid4().hex + ".jpg"

    with open(os.path.join(cartella, nome), "wb") as file:
        file.write(dati)

    return nome


def elimina_foto(percorso_foto, cartella):
    """Cancella una foto dal disco, se esiste."""
    percorso = os.path.join(cartella, os.path.basename(percorso_foto))
    if os.path.exists(percorso):
        os.remove(percorso)
