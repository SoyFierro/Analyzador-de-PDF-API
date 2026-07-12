# PDF Analyzer API

API REST en Python para analizar documentos PDF usando Google gemini-3.5-flash, con autenticación JWT

## Requisitos

- Python 3.11+
- API key de Google Gemini

## Instalación

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate

pip install -r requirements.txt
```

## Configuración

Crea o edita el archivo `.env` en la raíz del proyecto:

```env
GEMINI_API_KEY=tu_api_key
GEMINI_MODEL_ID=gemini-3.5-flash
JWT_SECRET_KEY=una_clave_secreta
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=1
APP_ENV=development
```

## Ejecución

```bash
uvicorn app.main:app --reload
```



## Endpoints

### 1. Health Check

```http
GET /health
```

Respuesta de ejemplo:

```json
{
  "status": "ok",
  "service": "PDF Analyzer API",
  "version": "1.0.0",
  "timestamp": "2025-06-29T12:00:00Z"
}
```

### 2. Login

```http
POST /auth/login
Content-Type: application/json

{
  "username": "",
  "password": ""
}
```

Respuesta de ejemplo:

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600,
  "user": {
    "username": "josue",
    "role": "user"
  }
}
```

### 3. Analizar PDF

```http
POST /pdf/analyze
Authorization: Bearer <access_token>
Content-Type: multipart/form-data

file: <archivo.pdf>
```

Respuesta de ejemplo:

```json
{
  "filename": "contrato_ejemplo.pdf",
  "analysis": {
    "description": "El documento es un contrato de servicios entre...",
    "document_type": "Contrato comercial",
    "language": "Español",
    "pages_detected": 4
  },
  "model_used": "gemini-1.5-flash",
  "processed_at": "2025-06-29T14:32:10Z"
}
```

## Validaciones

- Solo se aceptan archivos PDF (`application/pdf` + magic bytes `%PDF-`)
- El endpoint `/pdf/analyze` requiere un JWT válido en el header `Authorization: Bearer <token>`
- Los demás formatos (Word, Excel, imágenes, etc.) devuelven `400 Bad Request`
