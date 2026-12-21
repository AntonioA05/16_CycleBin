# Riconoscimento dei rifiuti: il resto dell'app usa solo riconosci_rifiuto
from pathlib import Path
from typing import Literal

from flask import current_app
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

# Il prompt sta in un file a parte, nella stessa cartella di questo
FILE_ISTRUZIONI = Path(__file__).parent / "istruzioni_ia.txt"


class Riconoscimento(BaseModel):
    """La risposta dell'IA: sempre questi campi, sempre di questi tipi."""
    # Literal = solo uno di questi valori; description = spiegazione che leggerà Gemini
    e_un_rifiuto: bool = Field(description="True se nella foto c'è un oggetto che si può buttare")
    oggetto: str = Field(description="Nome dell'oggetto, es. Bottiglia d'acqua")
    materiale: str = Field(description="Materiale principale, es. PET")
    categoria: Literal[
        "organico", "carta", "bicchieri_carta", "cartoni_bevande", "plastica", "vetro",
        "metalli", "indifferenziato", "raee", "pile", "farmaci", "nessuna",
    ] = Field(description="Categoria di raccolta; nessuna se non è un rifiuto o non rientra nelle altre")
    affidabilita: Literal["alta", "media", "bassa"] = Field(description="Quanto è sicuro il riconoscimento")
    consiglio: str = Field(description="Come preparare l'oggetto, senza nominare il bidone")


class ErroreRiconoscimento(Exception):
    """Il riconoscimento non è riuscito (rete, chiave, credito finito...)."""


def riconosci_rifiuto(foto, mime_type):
    """Dice cos'è l'oggetto nella foto. Solleva ErroreRiconoscimento se non riesce."""
    # IA finta: risposta fissa, senza chiamare Gemini e senza spendere
    if current_app.config["USA_IA_FINTA"]:
        return Riconoscimento(
            e_un_rifiuto=True,
            oggetto="Bottiglia d'acqua",
            materiale="PET",
            categoria="plastica",
            affidabilita="alta",
            consiglio="Svuotala e schiacciala per il lungo.",
        )

    return chiama_gemini(foto, mime_type)


def chiama_gemini(foto, mime_type):
    """Manda la foto a Gemini e restituisce un Riconoscimento."""
    istruzioni = FILE_ISTRUZIONI.read_text(encoding="utf-8")

    try:
        client = genai.Client(
            api_key=current_app.config["GEMINI_API_KEY"],
            http_options=types.HttpOptions(timeout=30000),  # millisecondi: al massimo 30 secondi
        )
        risposta = client.models.generate_content(
            model=current_app.config["GEMINI_MODELLO"],
            contents=[
                types.Part.from_bytes(data=foto, mime_type=mime_type),
                "Che oggetto c'è in questa foto?",
            ],
            config=types.GenerateContentConfig(
                system_instruction=istruzioni,
                response_mime_type="application/json",
                response_schema=Riconoscimento,  # Gemini deve rispondere con questi campi
            ),
        )
    except Exception as errore:  # rete assente, chiave sbagliata, credito finito...
        raise ErroreRiconoscimento("Servizio non disponibile.") from errore

    # parsed è la risposta già trasformata in Riconoscimento; None se non è valida
    if risposta.parsed is None:
        raise ErroreRiconoscimento("Risposta non valida.")
    return risposta.parsed
