import json
import re

import google.generativeai as genai
from fastapi import HTTPException, status

from app.config import GEMINI_API_KEY, GEMINI_MODEL_ID

ANALYSIS_PROMPT = """Analiza el documento PDF adjunto y responde ÚNICAMENTE con un JSON válido (sin markdown) con esta estructura:
{
  "description": "descripción detallada del contenido del documento",
  "document_type": "tipo de documento detectado",
  "language": "idioma principal del documento",
  "pages_detected": número entero de páginas detectadas
}
"""


def _extract_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {
            "description": text,
            "document_type": "Desconocido",
            "language": "Desconocido",
            "pages_detected": 0,
        }


def analyze_pdf(content: bytes) -> dict:
    if not GEMINI_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="GEMINI_API_KEY no configurada.",
        )

    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel(GEMINI_MODEL_ID)

    try:
        response = model.generate_content(
            [
                {"mime_type": "application/pdf", "data": content},
                ANALYSIS_PROMPT,
            ]
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Error al comunicarse con Gemini: {exc}",
        ) from exc

    if not response.text:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gemini no devolvió una respuesta válida.",
        )

    return _extract_json(response.text)
