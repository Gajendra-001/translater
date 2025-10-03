# Nepali & Sinhalese OCR Translator (Offline)

Django-based web app that extracts text from Nepali (`nep`) and Sinhalese (`sin`) images/PDFs using Tesseract OCR and translates to English using MarianMT (Helsinki-NLP) models, fully offline inside Docker.

## Tech Stack
- Backend: Django 4.2, DRF
- OCR: Tesseract (`tesseract-ocr-nep`, `tesseract-ocr-sin`)
- Translation: MarianMT (`opus-mt-ne-en`, `opus-mt-si-en`) via Transformers + PyTorch
- PDF: PyMuPDF, pdf2image
- Frontend: TailwindCSS, Alpine.js
- DB: SQLite3
- Deployment: Docker + docker-compose

## Quick Start
```bash
chmod +x start.sh
./start.sh
```
App: http://localhost:8000
Admin: http://localhost:8000/admin

## Development
- Models: `translator/models.py`
- Services: `translator/services/`
- Views/API: `translator/views.py`
- Templates: `translator/templates/translator/`

## API
- POST `/api/translate/` multipart with `source_language` in {`nep`,`sin`} and `file_upload`.
- GET `/status/<job_id>/` returns job status JSON.
- GET `/download/<job_id>/` returns translated text `.txt`.

## Notes
- Models are cached into `/app/models` during Docker build for offline use.
- File size limited to 10MB; images (JPG/PNG/WebP) and PDFs supported.

## Troubleshooting
- If OCR confidence is low, ensure 300 DPI PDFs and clear images.
- On first run, Docker build downloads ML models (can take time).

## License
MIT

## Translation Backends

### LibreTranslate (Default - Recommended)
- Uses LibreTranslate service for online translation
- Set backend: `TRANSLATE_BACKEND=libretranslate`
- Language codes: `ne` (Nepali), `si` (Sinhala), `en` (English)
- No model downloads needed - runs in separate container

### NLLB-200 Integration (Optional Offline)
- Set backend to NLLB via env:
  - `TRANSLATE_BACKEND=nllb`
  - `NLLB_MODEL_DIR=/app/models/nllb-model`
- Place model folder on host at `./models/nllb-model` (mounted into container).
- Language codes used:
  - Nepali: `npi_Deva`
  - Sinhala: `sin_Sinh`
  - Target English: `eng_Latn`

### Offline Model Placement (NLLB only)
If your network blocks Hugging Face:
1. Download the model on any machine with access:
   - `huggingface-cli download facebook/nllb-200-distilled-600M --local-dir ./nllb-model --local-dir-use-symlinks False`
2. Copy the folder into your project at `models/nllb-model`.
3. Set `TRANSLATE_BACKEND=nllb` in docker-compose.yml
4. Restart `./start.sh`.

### Services
- LibreTranslate: http://localhost:5000 (translation API)
- Django App: http://localhost:8001 (main application)
