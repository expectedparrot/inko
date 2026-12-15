"""Registration and printed identifiers only; all handwriting is read by a vision LLM."""
from pathlib import Path
import cv2
import numpy as np
from .envelope import InkoError
PX = 8
IMG_EXT = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp", ".heic", ".heif"}
MAX_SIDE = 3000
_params = cv2.aruco.DetectorParameters()
_params.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
ARUCO = cv2.aruco.ArucoDetector(cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50), _params)
def iter_pages(inputs, color=False):
    files = []
    for item in inputs:
        p = Path(item)
        if p.is_dir():
            # oldest first, so that a student's later upload of the same page replaces the earlier one
            files += sorted((f for f in p.iterdir() if f.suffix.lower() in IMG_EXT | {".pdf"}),
                            key=lambda f: (f.stat().st_mtime, f.name))
        elif p.exists():
            files.append(p)
        else:
            raise InkoError("NOT_FOUND", f"{p} not found", exit_code=3)
    for f in files:
        if f.suffix.lower() == ".pdf":
            import pymupdf
            with pymupdf.open(f) as doc:
                for i, page in enumerate(doc, 1):
                    pix = page.get_pixmap(dpi=200, colorspace=pymupdf.csRGB if color else pymupdf.csGRAY)
                    shape = (pix.height, pix.width, 3) if color else (pix.height, pix.width)
                    img = np.frombuffer(pix.samples, np.uint8).reshape(shape)
                    if color:
                        img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
                    yield f"{f.name} p{i}", img.copy()
        else:
            yield f.name, load_image(f, color=color)

def load_image(path, color=False):
    """Grayscale image, or None if the file cannot be read. Handles iPhone HEIC if pillow-heif is installed."""
    img = cv2.imread(str(path), cv2.IMREAD_COLOR if color else cv2.IMREAD_GRAYSCALE)
    if img is None:
        try:
            from PIL import Image, ImageOps
            try:
                import pillow_heif
                pillow_heif.register_heif_opener()
            except ImportError:
                pass
            img = np.array(ImageOps.exif_transpose(Image.open(path)).convert("RGB" if color else "L"))
            if color:
                img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
        except Exception:
            return None
    return img

def straighten(gray, layout):
    """Find the corner markers and warp the page to canonical coordinates.
    Returns (page, None), or (None, reason) when the image should be redone."""
    if max(gray.shape) > MAX_SIDE:
        f = MAX_SIDE / max(gray.shape)
        gray = cv2.resize(gray, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    detection = cv2.cvtColor(gray, cv2.COLOR_BGR2GRAY) if gray.ndim == 3 else gray
    corners, ids, _ = ARUCO.detectMarkers(detection)
    best = {}
    for c, i in zip(corners, ids.flatten() if ids is not None else []):
        if str(i) in layout["markers"]:
            area = cv2.contourArea(c)
            if area > best.get(int(i), (0, None))[0]:
                best[int(i)] = (area, c.reshape(4, 2))
    if len(best) < 3:
        return None, "corner squares not found (too blurry, corner cut off, or not a sheet)"
    s = layout["marker_mm"]
    src, dst = [], []
    for i, (_, c) in best.items():
        x, y = layout["markers"][str(i)]
        src += list(c)
        dst += [[x, y], [x + s, y], [x + s, y + s], [x, y + s]]
    src, dst = np.float32(src), np.float32(dst) * PX
    H, _ = cv2.findHomography(src, dst, 0)
    if H is None:
        return None, "corner squares not found (too blurry, corner cut off, or not a sheet)"
    # a flat page fits one perspective transform; a curled or folded one does not
    fit = cv2.perspectiveTransform(src.reshape(-1, 1, 2), H).reshape(-1, 2)
    if float(np.sqrt(((fit - dst) ** 2).sum(axis=1).mean())) / PX > 0.7:
        return None, "page is not lying flat (curled or folded)"
    # every corner square's position must be inside the picture, even one that was not detected
    spots = np.float32([[x + s / 2, y + s / 2] for x, y in layout["markers"].values()]) * PX
    back = cv2.perspectiveTransform(spots.reshape(-1, 1, 2), np.linalg.inv(H)).reshape(-1, 2)
    h, w = gray.shape[:2]
    if (back[:, 0] < 0).any() or (back[:, 0] > w).any() or (back[:, 1] < 0).any() or (back[:, 1] > h).any():
        return None, "part of the page is outside the picture"
    W, Hh = layout["page_mm"]
    page = cv2.warpPerspective(gray, H, (int(W * PX), int(Hh * PX)), flags=cv2.INTER_LINEAR,
                               borderValue=(255, 255, 255) if gray.ndim == 3 else 255)
    return page, None

def read_qr(page, layout):
    if page.ndim == 3:
        page = cv2.cvtColor(page, cv2.COLOR_BGR2GRAY)
    x, y, s = layout["qr_mm"]
    pad = 4
    crop = page[int((y - pad) * PX):int((y + s + pad) * PX), int((x - pad) * PX):int((x + s + pad) * PX)]
    big = cv2.resize(crop, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    _, binary = cv2.threshold(crop, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    variants = [crop, big, binary]
    try:
        import zxingcpp
        for v in variants:
            for r in zxingcpp.read_barcodes(v):
                if r.text.startswith("BS1|"):
                    return r.text
    except ImportError:
        pass
    det = cv2.QRCodeDetector()
    for v in variants:
        try:
            text, _, _ = det.detectAndDecode(v)
        except cv2.error:
            text = ""
        if text.startswith("BS1|"):
            return text
    return None
