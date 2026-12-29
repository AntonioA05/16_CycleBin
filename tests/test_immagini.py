import io

import pytest
from PIL import Image

from servizi.immagini import prepara_immagine


def crea_immagine(larghezza, altezza, formato="JPEG", modo="RGB"):
    """Byte di un'immagine di prova."""
    immagine = Image.new(modo, (larghezza, altezza), "green")

    buffer = io.BytesIO()
    immagine.save(buffer, formato)
    return buffer.getvalue()


def apri(dati):
    return Image.open(io.BytesIO(dati))


def test_foto_grande_viene_rimpicciolita_e_diventa_jpeg():
    dati = crea_immagine(3000, 2000, "PNG", "RGBA")

    risultato = apri(prepara_immagine(dati))

    assert risultato.size == (1024, 683)
    assert risultato.format == "JPEG"


def test_dati_che_non_sono_un_immagine_danno_errore():
    with pytest.raises(ValueError):
        prepara_immagine(b"ciao")


def test_formato_non_ammesso_da_errore():
    dati = crea_immagine(100, 100, "BMP")

    with pytest.raises(ValueError):
        prepara_immagine(dati)
