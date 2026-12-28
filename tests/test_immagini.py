# Test di servizi/immagini.py: controllano che prepara_immagine rimpicciolisca le foto
# e rifiuti i file che non vanno bene.
#
# Ogni test segue sempre lo stesso schema:
#   1. preparo i dati di partenza
#   2. eseguo la funzione da controllare
#   3. controllo il risultato con assert ("sono sicuro che questo è vero")
# pytest esegue da solo tutte le funzioni che iniziano con "test_".

import io

import pytest
from PIL import Image

from servizi.immagini import prepara_immagine


# --- Funzioni di aiuto (non sono test: non iniziano con "test_") ---

def crea_immagine(larghezza, altezza, formato="JPEG", modo="RGB"):
    """Crea al volo i byte di un'immagine tutta verde, senza file veri."""
    # Image.new crea un'immagine di un solo colore, della misura indicata.
    # modo "RGB" = colori normali, "RGBA" = colori + trasparenza.
    immagine = Image.new(modo, (larghezza, altezza), "green")

    # La salvo in un "file finto" in memoria e ne prendo i byte,
    # cioè esattamente quello che arriverebbe dal browser.
    buffer = io.BytesIO()
    immagine.save(buffer, formato)
    return buffer.getvalue()


def apri(dati):
    """Riapre i byte restituiti da prepara_immagine per poterli controllare."""
    # È l'operazione opposta: dai byte torno a un'immagine,
    # così posso guardarne la misura (.size) e il formato (.format).
    return Image.open(io.BytesIO(dati))


# --- Test ---

def test_foto_grande_viene_rimpicciolita_e_diventa_jpeg():
    # 1. Preparo: un PNG grande con trasparenza (RGBA).
    #    Usando un PNG trasparente questo test controlla tre cose insieme:
    #    rimpicciolimento, conversione in JPEG e gestione della trasparenza
    #    (se mancasse convert("RGB") il salvataggio in JPEG darebbe errore).
    dati = crea_immagine(3000, 2000, "PNG", "RGBA")

    # 2. Eseguo la funzione e riapro il risultato per guardarlo.
    risultato = apri(prepara_immagine(dati))

    # 3. Controllo.
    #    Misura: 3000x2000 ha proporzioni 3:2, quindi con la larghezza a 1024
    #    l'altezza diventa 1024 * 2/3 = 682,67 -> 683.
    assert risultato.size == (1024, 683)
    assert risultato.format == "JPEG"


def test_dati_che_non_sono_un_immagine_danno_errore():
    # pytest.raises controlla che il codice al suo interno sollevi l'errore indicato:
    # il test passa SOLO se prepara_immagine solleva ValueError.
    # b"ciao" sono dei byte qualsiasi, non un'immagine.
    with pytest.raises(ValueError):
        prepara_immagine(b"ciao")


def test_formato_non_ammesso_da_errore():
    # 1. Preparo un'immagine vera, ma in formato BMP, che non è tra i FORMATI_AMMESSI.
    dati = crea_immagine(100, 100, "BMP")

    # 2-3. Eseguo e controllo che venga rifiutata con ValueError.
    with pytest.raises(ValueError):
        prepara_immagine(dati)
