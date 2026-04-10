from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from pdf2image import convert_from_bytes
from PIL import Image
from pypdf import PdfReader
import pytesseract
import io

app = FastAPI()

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/ocr")
async def ocr(
    file: UploadFile = File(...),
    language: str = Form("deu+eng"),
    mode: str = Form("auto"),
):
    content = await file.read()
    filename = (file.filename or "").lower()

    try:
        # PDF behandeln
        if filename.endswith(".pdf") or file.content_type == "application/pdf":
            if mode in ("auto", "text-first"):
                try:
                    reader = PdfReader(io.BytesIO(content))
                    text = "\n".join(page.extract_text() or "" for page in reader.pages).strip()
                    if text:
                        return {
                            "success": True,
                            "source": "embedded_text",
                            "text": text,
                        }
                except Exception:
                    pass

            images = convert_from_bytes(content)
            pages = []
            for img in images:
                pages.append(pytesseract.image_to_string(img, lang=language))
            return {
                "success": True,
                "source": "ocr_pdf",
                "text": "\n\n".join(pages).strip(),
            }

        # Bild behandeln
        image = Image.open(io.BytesIO(content))
        text = pytesseract.image_to_string(image, lang=language)
        return {
            "success": True,
            "source": "ocr_image",
            "text": text.strip(),
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))