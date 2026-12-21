from io import BytesIO

import zxingcpp
from fastapi import APIRouter, File, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

router = APIRouter(tags=["qrcode"])

MAX_IMAGE_BYTES = 10 * 1024 * 1024


@router.post("/api/qrcode")
def decode_qrcode(file: UploadFile = File(...)) -> dict[str, str]:
    data = file.file.read(MAX_IMAGE_BYTES + 1)
    if len(data) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=413, detail="Image too large")

    try:
        image = Image.open(BytesIO(data))
        image.load()
    except (UnidentifiedImageError, OSError):
        raise HTTPException(status_code=400, detail="Invalid image")

    result = zxingcpp.read_barcode(image)
    if result is None or result.format != zxingcpp.BarcodeFormat.QRCode:
        raise HTTPException(status_code=400, detail="No QR code found")

    return {"content": result.text}
