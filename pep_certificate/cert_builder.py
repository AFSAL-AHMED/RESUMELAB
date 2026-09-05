"""
Premium White & Gold Certificate — Refined Typography.

Fonts: Cinzel Bold (title) · Playfair Display Bold Italic (name)
       Montserrat Regular / SemiBold / Italic (all body)
Design: Minimal, selective gold, clean hierarchy, breathing room.
"""
import os
import textwrap
from datetime import datetime
from pathlib import Path

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from pep_certificate.config import CERT_THEMES, OUTPUT_DIR
from pep_certificate.qr_utils import save_qr_temp

# ── Page ───────────────────────────────────────────────────────────────────────
PAGE_W, PAGE_H = landscape(A4)
CX = PAGE_W / 2

# ── Palette ────────────────────────────────────────────────────────────────────
BG         = HexColor("#FFFFFF")    # white background
GOLD       = HexColor("#B8860B")    # selective: title + name only (darkened for white bg)
GOLD_MID   = HexColor("#8B6914")    # subtitle, underline, border
GOLD_SUB   = HexColor("#5C4510")    # fine lines, cert-id, border inner
TEXT       = HexColor("#1A1A1A")    # primary body text (near-black for white bg)
TEXT_FAINT = HexColor("#555555")    # secondary / subtle text

# ── Font registration ──────────────────────────────────────────────────────────
FONTS_DIR = Path(__file__).parent / "fonts"

# Logical font names used throughout
F_TITLE   = "Times-Bold"          # fallback
F_NAME    = "Times-BoldItalic"    # fallback
F_BODY    = "Helvetica"           # fallback
F_BOLD    = "Helvetica-Bold"      # fallback
F_ITALIC  = "Helvetica-Oblique"   # fallback

def _register():
    global F_TITLE, F_NAME, F_BODY, F_BOLD, F_ITALIC

    FD = Path("C:/Windows/Fonts")

    def _try(reg_name: str, filenames: list) -> str | None:
        """Try registering a font from a list of fallback filenames."""
        for fn in filenames:
            # Try exact case, lower, upper
            for candidate in [fn, fn.lower(), fn.upper()]:
                fp = FD / candidate
                if fp.exists():
                    try:
                        pdfmetrics.registerFont(TTFont(reg_name, str(fp)))
                        return reg_name
                    except Exception:
                        pass
        return None

    # Also search pep_certificate/fonts/ for downloaded Google Fonts
    GFONTS = Path(__file__).parent / "fonts"

    def _try_gfont(reg_name: str, filename: str) -> str | None:
        fp = GFONTS / filename
        if fp.exists() and fp.stat().st_size > 10000:
            try:
                pdfmetrics.registerFont(TTFont(reg_name, str(fp)))
                return reg_name
            except Exception:
                pass
        return None

    # ── F_TITLE: Cinzel-Bold → Book Antiqua Bold → Garamond Bold ─────────────
    result = (_try_gfont("CinzelBold", "Cinzel-Bold.ttf")
              or _try("BookAntiquaBold",    ["BOOKOSB.TTF", "BOOKOS.TTF"])
              or _try("PalatinoLinoBold",   ["PALAB.TTF", "palab.ttf"])
              or _try("GaramondBold",       ["GARABD.TTF", "garabd.ttf"]))
    if result: globals()["F_TITLE"] = result

    # ── F_NAME: Baskerville → Playfair BoldItalic → Book Antiqua BoldItalic ─────
    result = (_try("Baskerville", ["BASKVILL.TTF", "baskvill.ttf"])
              or _try_gfont("PlayfairBI", "PlayfairDisplay-BoldItalic.ttf")
              or _try("BookAntiquaBI",   ["BOOKOSBI.TTF", "bookosbi.ttf"])
              or _try("GeorgiaBoldIt",   ["Georgiaz.ttf", "GEORGIAZ.TTF"])
              or _try("PalatinoLinoBI",  ["PALABI.TTF", "palabi.ttf"]))
    if result: globals()["F_NAME"] = result

    # ── F_BODY: Montserrat Regular → Segoe UI → Calibri ──────────────────────
    result = (_try_gfont("MontserratReg", "Montserrat-Regular.ttf")
              or _try("SegoeUI",     ["segoeui.ttf", "SEGOEUI.TTF"])
              or _try("CalibriReg",  ["calibri.ttf", "CALIBRI.TTF"]))
    if result: globals()["F_BODY"] = result

    # ── F_BOLD: Montserrat SemiBold → Segoe UI Bold → Calibri Bold ───────────
    result = (_try_gfont("MontserratSB", "Montserrat-SemiBold.ttf")
              or _try("SegoeUIBold",  ["segoeuisb.ttf", "segoeuib.ttf", "SEGOEUIB.TTF"])
              or _try("CalibriBold",  ["calibrib.ttf", "CALIBRIB.TTF"]))
    if result: globals()["F_BOLD"] = result

    # ── F_ITALIC: Montserrat Italic → Segoe UI Italic → Calibri Italic ───────
    result = (_try_gfont("MontserratIt", "Montserrat-Italic.ttf")
              or _try("SegoeUIItalic", ["segoeuii.ttf", "SEGOEUII.TTF"])
              or _try("CalibriItalic", ["calibrii.ttf", "CALIBRII.TTF"]))
    if result: globals()["F_ITALIC"] = result

    print(f"   🔤 Fonts: Title={F_TITLE} | Name={F_NAME} | Body={F_BODY}")

_register()


# ── Subtitle map (all cert types) ─────────────────────────────────────────────
SUBTITLES = {
    "Completion":           "OF  COMPLETION",
    "Appreciation":         "OF  APPRECIATION",
    "Active Participation": "OF  APPRECIATION",   # per user request
    "Excellence":           "OF  EXCELLENCE",
}

# ── Incharge ───────────────────────────────────────────────────────────────────
INCHARGE_NAME  = "Dr. Sumathi"
INCHARGE_TITLE = "Programme Coordinator"
INCHARGE_DEPT  = "AI/ML Placement Empowerment Programme"


# ── Drawing utils ──────────────────────────────────────────────────────────────

def _c(c, y, txt, font, size, color):
    c.setFont(font, size); c.setFillColor(color)
    c.drawCentredString(CX, y, txt)

def _l(c, x, y, txt, font, size, color):
    c.setFont(font, size); c.setFillColor(color)
    c.drawString(x, y, txt)

def _r(c, x, y, txt, font, size, color):
    c.setFont(font, size); c.setFillColor(color)
    c.drawRightString(x, y, txt)

def _hline(c, x1, x2, y, color, w=0.7):
    c.setStrokeColor(color); c.setLineWidth(w)
    c.line(x1, y, x2, y)

def _spaced(c, y, text, font, size, color, gap=4.0):
    """Draw text with manual letter spacing, centered."""
    c.setFont(font, size); c.setFillColor(color)
    total = sum(c.stringWidth(ch, font, size) for ch in text) + gap * (len(text) - 1)
    x = (PAGE_W - total) / 2
    for ch in text:
        c.drawString(x, y, ch)
        x += c.stringWidth(ch, font, size) + gap

def _multi(c, lines, y, font, size, color, leading=18):
    """Draw multiple centered lines."""
    c.setFont(font, size); c.setFillColor(color)
    for ln in lines:
        c.drawCentredString(CX, y, ln)
        y -= leading
    return y

def _wrap_c(c, text, y, font, size, color, max_chars=85, leading=17):
    """Wrap and center text; return y after last line."""
    c.setFont(font, size); c.setFillColor(color)
    for line in textwrap.wrap(text, width=max_chars):
        c.drawCentredString(CX, y, line)
        y -= leading
    return y


# ── Main cert ──────────────────────────────────────────────────────────────────

def _draw(c: canvas.Canvas, student: dict, cert_id: str,
          appreciation_text: str, date_str: str):

    cert_type = student.get("cert_type", "Completion")
    subtitle  = SUBTITLES.get(cert_type, "OF  COMPLETION")
    name      = student.get("name", "Student Name")
    dept      = student.get("dept", "")
    reg       = student.get("reg_no", "")

    PAD  = 22
    LMARG = PAD + 26
    RMARG = PAGE_W - PAD - 26

    # ── 1. Dark background ────────────────────────────────────────────────────
    c.setFillColor(BG)
    c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)

    # ── 2. Outer border (single thin gold line) ───────────────────────────────
    c.setStrokeColor(GOLD_MID)
    c.setLineWidth(1.4)
    c.rect(PAD, PAD, PAGE_W - 2*PAD, PAGE_H - 2*PAD, fill=0, stroke=1)

    # Inner hairline border
    c.setStrokeColor(GOLD_SUB)
    c.setLineWidth(0.5)
    c.rect(PAD+8, PAD+8, PAGE_W-2*(PAD+8), PAGE_H-2*(PAD+8), fill=0, stroke=1)

    # ── 3. Top accent ─────────────────────────────────────────────────────────
    TOP = PAGE_H - PAD - 10

    # Thin accent line
    _hline(c, LMARG, RMARG, TOP - 26, GOLD_SUB, 0.4)

    # ── 4. "CERTIFICATE" ──────────────────────────────────────────────────────
    CERT_Y = TOP - 80
    _spaced(c, CERT_Y, "CERTIFICATE", F_TITLE, 50, GOLD, gap=8.0)

    # ── 5. Subtitle ───────────────────────────────────────────────────────────
    SUB_Y = CERT_Y - 40
    _spaced(c, SUB_Y, subtitle, F_BOLD, 13, GOLD_MID, gap=4.5)

    # ── 6. Divider with small center mark ────────────────────────────────────
    DIV1 = SUB_Y - 24
    _hline(c, LMARG + 80, CX - 10, DIV1, GOLD_SUB, 0.6)
    _hline(c, CX + 10,    RMARG - 80, DIV1, GOLD_SUB, 0.6)
    # Center dot
    c.setFillColor(GOLD_MID)
    c.circle(CX, DIV1, 3, fill=1, stroke=0)

    # ── 7. "This certificate is proudly presented to" ─────────────────────────
    PRES_Y = DIV1 - 32
    _c(c, PRES_Y, "This certificate is proudly presented to",
       F_ITALIC, 11, TEXT_FAINT)

    # ── 8. Recipient name — MOST PROMINENT ───────────────────────────────────
    NAME_Y = PRES_Y - 64
    c.setFont(F_NAME, 48)
    c.setFillColor(GOLD)
    c.drawCentredString(CX, NAME_Y, name)

    # Elegant underline
    nw = c.stringWidth(name, F_NAME, 48)
    _hline(c, CX - nw/2 + 10, CX + nw/2 - 10, NAME_Y - 9, GOLD_MID, 0.8)

    # ── 9. Department & Reg (two-line block) ──────────────────────────────────
    INFO_Y = NAME_Y - 28
    
    if dept:
        dept_str = dept.replace("Science Engineering", "Science & Engineering")
        if not dept_str.lower().startswith("department"):
            dept_str = f"Department of {dept_str}"
        _c(c, INFO_Y, dept_str, F_BOLD, 10, TEXT_FAINT)
        INFO_Y -= 14

    if reg:
        _c(c, INFO_Y, f"Register Number: {reg}", F_BODY, 9.5, TEXT_FAINT)
        
    # ── 10. Description (3–4 clean lines) ────────────────────────────────────
    DESC_Y = INFO_Y - 28
    _c(c, DESC_Y,
       "has successfully participated in and completed the",
       F_BODY, 13, TEXT)

    DESC_Y -= 20
    c.setFont(F_BOLD, 14); c.setFillColor(GOLD_MID)
    c.drawCentredString(CX, DESC_Y,
       "AI/ML Placement Empowerment Programme 2026")

    DESC_Y -= 20
    _c(c, DESC_Y,
       "demonstrating sincere commitment, active engagement, and a strong drive to learn.",
       F_BODY, 12.5, TEXT)

    # ── 11. Appreciation line (1–2 lines, italic, no quotes) ─────────────────
    appr  = [l.strip() for l in appreciation_text.strip().split("\n") if l.strip()]
    APPR_Y = DESC_Y - 22
    for line in appr[:2]:
        APPR_Y = _wrap_c(c, line, APPR_Y, F_ITALIC, 12, TEXT_FAINT,
                          max_chars=95, leading=18)

    # ── 12. Footer ────────────────────────────────────────────────────────────
    FOOT_DIV = 140                                   # raised for more room
    _hline(c, LMARG, RMARG, FOOT_DIV, GOLD_SUB, 0.6)

    # Date — sits just below the divider line (left)
    _l(c, LMARG, FOOT_DIV - 20, date_str, F_BOLD, 10, TEXT)

    # Signature block (right) — pushed down to leave signing space below footer line
    SIG_Y = FOOT_DIV - 55            # signature underline 55pt below footer divider
    _hline(c, RMARG - 165, RMARG, SIG_Y, GOLD_MID, 0.8)
    _r(c, RMARG, SIG_Y - 17, INCHARGE_NAME,  F_BOLD,  11,   GOLD)
    _r(c, RMARG, SIG_Y - 31, INCHARGE_TITLE, F_BODY,   9,   TEXT_FAINT)
    _r(c, RMARG, SIG_Y - 43, INCHARGE_DEPT,  F_BODY,   8.5, GOLD_SUB)

    # ── 13. QR code — raised higher, Cert ID below it ────────────────────────
    QR_SZ = 50
    QR_X  = LMARG
    QR_Y  = 58              # top at y=108, well inside border, gap from date ≈ 12pt

    qr_tmp = save_qr_temp(cert_id)
    try:
        c.drawImage(qr_tmp, QR_X, QR_Y, width=QR_SZ, height=QR_SZ)
        # Certificate ID below the QR
        _l(c, QR_X, QR_Y - 12, f"Certificate ID: {cert_id}", F_BOLD, 7, GOLD_SUB)
    finally:
        os.unlink(qr_tmp)









# ── Public API ─────────────────────────────────────────────────────────────────

def build_certificate(student: dict, cert_id: str,
                       appreciation_text: str) -> Path:
    """Build the premium PDF certificate and return its path."""
    date_str  = datetime.now().strftime("%d %B %Y")
    safe_name = "".join(
        ch for ch in student.get("name", "Student") if ch.isalnum() or ch == " "
    ).strip().replace(" ", "_")

    filename  = f"{cert_id}_{safe_name}.pdf"
    out_path  = OUTPUT_DIR / filename

    cv = canvas.Canvas(str(out_path), pagesize=landscape(A4))
    _draw(cv, student, cert_id, appreciation_text, date_str)
    cv.save()

    print(f"   📄 Certificate saved → {filename}")
    return out_path
