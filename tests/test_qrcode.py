import base64
from io import BytesIO

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from octopus.main import create_app

QR_TEXT_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAASIAAAEiAQAAAAB1xeIbAAABfUlEQVR4nO1ZS4rDMAyV7UCXDvQAPUpzs7lacpS5Qb0MeFCRbaUw0JluHP/0FsUOgjyeFelZVQj/Y9MfBAFIFEOUYIgSDFGCIUqUVkIlTLSaAMDxk6UoryGi7kh4hJUHtYAJD7AN9o1HuSPHGekLKMyr56jp1x7BXX0FvPSAUWqxu6qQV895b6m0O8p7MMirgrz0OFFbMDUz5b2bqNf+RJtTmtcAeY/HHrfZ0BabYK+bjoJoJe/IDZZWuFp6Fi0nIq61stc9aA/WHybfkOwGcWWTL9rn1B7jtYpkD6cA9nXVEu0za7/aUGlSuYkr+gIk70+o949UaWLlj9keDkDyPr/P8fEnbd3VK7BZ3qgl6s0cE4D8vbpR8n9fZJZ2isckvHptuNwSpNeeOcd0FzqKXaXWm+2Nf2PEOWYAbiq03uN2Wyt73VUUUrarL9zlf6vT55gJboa6cqJj7bc4sTTAztL4FtjrvuaYwHa/LC8tUQmiBEOUYIgSDFGC8ZkST8ez2LmfOeZdAAAAAElFTkSuQmCC"
)
QR_URL_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAXIAAAFyAQAAAADAX2ykAAACxUlEQVR4nO1bW4rjMBCslg37KcMcYI8i32zYI+0N4qPMAQL2Z8Cml25JzsQDsrOQYCddHxnHXQShotUvDTHuQefuogPGL8Ot2Jcwfhluxb6E8ctwK/YljF+GW7EvYfx32B9KqAEMNdAREYCJqB2yrX3ierbD3cF9Y35gQa/Pk0gLUItKkq9KTbzv9W+GezN+nf4ODRD+AgRUI8Gfa8bwMTKG9O5J63HGf/D++BEIX3JI/x4f8ftluBX7Esbf5r/fMNUMjDWp44pPf4ftZxlup/p6CbCDPlZM4SShd/gY9R3veP3O+Fv2p9MUuUE6miWJ1oSZWkmiBbf8zXDG34H/8vVF11TQrCobbhuYplcZbmd8xOInxNIo1UK5IKp+GE57W78z/ob94T+NKn0hdE06kPnkL+lUDjzG49r286D+Cz+CT1nLBJ8Mqfth/ntYfVmkZRZpQ18luVmVVuHjVzufj6ovxGv5FMOsiowbVWHx91X8F15fzK6L1J2Oh7TlV8fUl2ev5X5OonvLn/Ey/lulqijMQTjESJxPb4u/x9UX8fCV79GJ80CQLf6+Bn+QDqTPXQ1pV2p+FUvhz147lc9cz1a4zcw3nx9Vo7SeR+4akPouhR4yadAx0tym3Nv6nfG36TsRw1+Igwqp831Mc3f6EjW3/Txs/7mKSVZqWGn9iwxtQlt9dFx9r8j5VepKQj8Upu8R9a31M093K4m/etdK5/sN0pDf7l+9yv1J+uzl/qTO931qYiHIYOmp69kMt5361vwh33DumhyEMfyKlZI+WX30MvfriLsW0EopZtLxTsdT1uOM/1h9w2mqKfBUE3wPdG0tKkv19F+/74y/q/uT3DXn+Ia7th4p9JJk+XPmmV5luJ3xEauihDRVuI4LOfWkbf57UH3J/r/7UHo54xfhyuYfMH4ZbsW+hPHLcCv2JYxfxtH35x+lpNfUfJ0JCwAAAABJRU5ErkJggg=="
)


def _to_jpeg(png: bytes) -> bytes:
    buf = BytesIO()
    Image.open(BytesIO(png)).convert("RGB").save(buf, format="JPEG")
    return buf.getvalue()


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("OCTOPUS_DB_PATH", str(tmp_path / "test.db"))
    with TestClient(create_app()) as client:
        yield client


def test_decode_qrcode_text(client):
    res = client.post("/api/qrcode", files={"file": ("qr.png", QR_TEXT_PNG, "image/png")})
    assert res.status_code == 200
    assert res.json() == {"content": "hello octopus"}


def test_decode_qrcode_url(client):
    res = client.post("/api/qrcode", files={"file": ("qr.png", QR_URL_PNG, "image/png")})
    assert res.status_code == 200
    assert res.json() == {"content": "https://example.com/path?x=1"}


def test_decode_qrcode_jpeg(client):
    res = client.post("/api/qrcode", files={"file": ("qr.jpg", _to_jpeg(QR_TEXT_PNG), "image/jpeg")})
    assert res.status_code == 200
    assert res.json() == {"content": "hello octopus"}


def test_decode_qrcode_invalid_image(client):
    res = client.post("/api/qrcode", files={"file": ("bad.png", b"not an image", "image/png")})
    assert res.status_code == 400
    assert res.json()["detail"] == "Invalid image"


def test_decode_qrcode_no_qr(client):
    buf = BytesIO()
    Image.new("RGB", (64, 64), "white").save(buf, format="PNG")
    res = client.post("/api/qrcode", files={"file": ("blank.png", buf.getvalue(), "image/png")})
    assert res.status_code == 400
    assert res.json()["detail"] == "No QR code found"


def test_decode_qrcode_missing_file(client):
    res = client.post("/api/qrcode")
    assert res.status_code == 422


def test_decode_qrcode_too_large(client):
    res = client.post(
        "/api/qrcode",
        files={"file": ("big.png", b"x" * (10 * 1024 * 1024 + 1), "image/png")},
    )
    assert res.status_code == 413
    assert res.json()["detail"] == "Image too large"
