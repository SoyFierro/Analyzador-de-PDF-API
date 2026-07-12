from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from fastapi import FastAPI, File, HTTPException, UploadFile, status, Depends
from fastapi.responses import JSONResponse

from app.auth import (
    LoginRequest,
    LoginResponse,
    UserInfo,
    authenticate_user,
    create_access_token,
    get_current_user,
)
from app.config import APP_VERSION, GEMINI_MODEL_ID, SERVICE_NAME
from app.gemini_service import analyze_pdf
from app.pdf_validator import ALLOWED_MIME, PdfValidationError, validate_pdf_file

app = FastAPI()


@app.exception_handler(PdfValidationError)
async def pdf_validation_exception_handler(_request, exc: PdfValidationError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "detail": "Tipo de archivo no válido. Solo se aceptan documentos PDF (.pdf).",
            "received_type": exc.received_type,
            "allowed_types": [ALLOWED_MIME],
        },
    )


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": SERVICE_NAME,
        "version": APP_VERSION,
        "timestamp": datetime.now(ZoneInfo("America/Mazatlan")).strftime("%Y-%m-%dT%H:%M:%Sz"),
    }


@app.post("/auth/login", response_model=LoginResponse)
def login(credentials: LoginRequest):
    user = authenticate_user(credentials.username, credentials.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales inválidas. Usuario o contraseña incorrectos.",
        )

    token, expires_in = create_access_token(user["username"], user["role"])
    return LoginResponse(
        access_token=token,
        token_type="bearer",
        expires_in=expires_in,
        user=UserInfo(username=user["username"], role=user["role"]),
    )


@app.post("/pdf/analyze")
async def analyze_document(

    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    content = await file.read()
    validate_pdf_file(file, content)

    analysis = analyze_pdf(content)

    return {
        "filename": file.filename,
        "analysis": {
            "description": analysis.get("description", ""),
            "document_type": analysis.get("document_type", "Desconocido"),
            "language": analysis.get("language", "Desconocido"),
            "pages_detected": analysis.get("pages_detected", 0),
        },
        "model_used": GEMINI_MODEL_ID,
        "processed_at": datetime.now(ZoneInfo("America/Mazatlan")).strftime("%Y-%m-%dT%H:%M:%Sz"),
    }
