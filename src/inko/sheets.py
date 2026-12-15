"""Notebook page geometry, registration markers and QR printing.
Adapted from Expected Parrot's BubbleSheet; BS1 identifiers remain compatible.
"""
import cv2
import qrcode
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from .branding import draw_brand, draw_draft
from .envelope import InkoError
MARGIN, MARKER, QR_SIZE, ALIGN, BUBBLE_R = 10.0, 12.0, 24.0, 3.0, 2.5
ARUCO = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
FONT, FONT_B = "Helvetica", "Helvetica-Bold"
for reg, bold in [
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ("/Library/Fonts/Arial Unicode.ttf", "/Library/Fonts/Arial Unicode.ttf"),
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
]:
    try:  # a Unicode font, so names outside Western European alphabets print correctly
        pdfmetrics.registerFont(TTFont("Sheet", reg))
        pdfmetrics.registerFont(TTFont("Sheet-Bold", bold))
        FONT, FONT_B = "Sheet", "Sheet-Bold"
        break
    except Exception:
        pass


def die(msg):
    raise InkoError("VALIDATION_ERROR", msg, exit_code=5)

def page_geometry(page_w, page_h):
    markers = {
        "0": [MARGIN, MARGIN],
        "1": [page_w - MARGIN - MARKER, MARGIN],
        "2": [MARGIN, page_h - MARGIN - MARKER],
        "3": [page_w - MARGIN - MARKER, page_h - MARGIN - MARKER],
    }
    return {
        "align_mm": ALIGN,
        "page_mm": [page_w, page_h],
        "markers": markers,
        "marker_mm": MARKER,
        "qr_mm": [page_w - MARGIN - MARKER - 6.0 - QR_SIZE, MARGIN, QR_SIZE],
        "bubble_r_mm": BUBBLE_R,
    }

class Page:
    """Thin wrapper so everything can be drawn in mm from the top-left."""

    def __init__(self, c, page_h):
        self.c, self.h = c, page_h

    def X(self, x):
        return x * mm

    def Y(self, y):
        return (self.h - y) * mm

    def cells(self, matrix, x, y, size):
        n = len(matrix)
        cell = size / n
        self.c.setFillGray(0)
        for r, row in enumerate(matrix):
            for col, on in enumerate(row):
                if on:  # slight overlap avoids hairline gaps between cells
                    self.c.rect(self.X(x + col * cell), self.Y(y + (r + 1) * cell),
                                cell * mm + 0.2, cell * mm + 0.2, stroke=0, fill=1)

    def text(self, x, y, s, size=9, bold=False, gray=0.0, align="left", max_w=None):
        font = FONT_B if bold else FONT
        if max_w:
            while size > 6 and pdfmetrics.stringWidth(s, font, size) > max_w * mm:
                size -= 0.5
        self.c.setFont(font, size)
        self.c.setFillGray(gray)
        fn = {"left": self.c.drawString, "right": self.c.drawRightString,
              "center": self.c.drawCentredString}[align]
        fn(self.X(x), self.Y(y), s)


def marker_matrix(marker_id):
    img = cv2.aruco.generateImageMarker(ARUCO, marker_id, 6)   # 6x6 px = 6x6 cells
    return [[px == 0 for px in row] for row in img]

def qr_matrix(payload):
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_Q, border=0)
    qr.add_data(payload)
    qr.make(fit=True)
    return qr.get_matrix()

def draw_submit_qr(p, layout, url):
    """Keep the personal URL and its quiet zone outside the grading reader's crop."""
    x, y, size = 28, 9, 30
    p.cells(qr_matrix(url), x, y, size)
    p.text(x + size / 2, 44, "Scan to complete", size=9, bold=True, align="center")
    p.c.linkURL(url, (p.X(x-2), p.Y(45), p.X(x+size+2), p.Y(y-2)), relative=0)

def draw_identifiers(p, layout, sid, page_no):
    for mid, (x, y) in layout["markers"].items():
        p.cells(marker_matrix(int(mid)), x, y, MARKER)
    p.cells(qr_matrix(f"BS1|{layout['survey_id']}|{sid}|{page_no}"), *layout["qr_mm"])
    p.c.setFillGray(0)
    for m in layout["align_marks"]:
        if m["page"] == page_no:
            p.c.rect(p.X(m["x"] - ALIGN / 2), p.Y(m["y"] + ALIGN / 2), ALIGN * mm, ALIGN * mm, stroke=0, fill=1)

def draw_spacer(c, height, width, draft=False):
    if draft:
        draw_draft(c, width, height)
    Page(c, height).text(20, 25, "Intentionally blank - duplex spacer. Do not upload.", size=10, gray=0.5)
    draw_brand(c, 20, 10)
    c.showPage()
