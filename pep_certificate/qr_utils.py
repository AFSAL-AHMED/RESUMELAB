"""
QR code generation for certificate verification.
The QR code links to the GitHub Pages verification URL.
"""
import qrcode
from PIL import Image
import tempfile
import os
from pathlib import Path

from pep_certificate.config import VERIFY_BASE_URL


def generate_qr_image(cert_id: str) -> Image.Image:
    """
    Return a Pillow Image of the QR code for the given certificate ID.
    Links to: {VERIFY_BASE_URL}?id={cert_id}
    """
    url = f"{VERIFY_BASE_URL}?id={cert_id}"

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=4,
        border=2,
    )
    qr.add_data(url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="#1A1A2E", back_color="white")
    return img.convert("RGB")


def save_qr_temp(cert_id: str) -> str:
    """Save QR code to a temp file and return the path (caller must delete)."""
    img = generate_qr_image(cert_id)
    tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    img.save(tmp.name)
    tmp.close()
    return tmp.name
