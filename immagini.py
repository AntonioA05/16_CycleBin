# Preparazione delle foto prima del riconoscimento: controllo e riduzione
import io

from PIL import Image, ImageOps

FORMATI_AMMESSI = ["JPEG", "PNG", "WEBP"]
LATO_MASSIMO = 1024


def prepara_immagine(dati):
    """Controlla la foto e la restituisce come JPEG raddrizzato e rimpicciolito.
    Solleva ValueError se non è un'immagine o il formato non è ammesso."""

    # Apri
    try:
        immagine = Image.open(io.BytesIO(dati))
        immagine.load()
    except OSError:
        raise ValueError("Il file non è un'immagine valida.")

    # Controlla il formato
    if immagine.format not in FORMATI_AMMESSI:
        raise ValueError("Formato non supportato: usa una foto JPEG, PNG o WEBP.")

    # Raddrizza, sistema i colori e rimpicciolisci
    immagine = ImageOps.exif_transpose(immagine)
    immagine = immagine.convert("RGB")
    immagine.thumbnail((LATO_MASSIMO, LATO_MASSIMO))

    # Salva come JPEG e restituisci i byte
    uscita = io.BytesIO()
    immagine.save(uscita, "JPEG", quality=85)
    return uscita.getvalue()
