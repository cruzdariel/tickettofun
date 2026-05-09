import os
import random
import time
import threading
import pandas as pd
from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from PIL import Image
from escpos.printer import Usb

# ================= CONFIG =================
CSV_PATH        = os.getenv("CSV_PATH", "adventures.csv")     # Place Name, Description, QR Image Path, time estimation
VENDOR_ID       = int(os.getenv("VENDOR_ID", 0x04B8))         # Epson vendor ID
PRODUCT_ID      = int(os.getenv("PRODUCT_ID", 0x0202))        # TM-H6000IV product ID (adjust if yours differs)
PAPER_WIDTH_DOTS= int(os.getenv("PAPER_WIDTH_DOTS", 512))     # safer than 576 on most 80mm Epson units
QR_MAX_WIDTH    = int(os.getenv("QR_MAX_WIDTH", 200))
LOGO_PATH       = os.getenv("LOGO_PATH", "logo.png")          # optional
# Optional USB tuning (uncomment if you need it on macOS)
USB_KWARGS = {
    # "in_ep": 0x82,
    # "out_ep": 0x01,
    # "interface": 0,
    # "timeout": 0,
}
# ==========================================

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-me")  # needed for flash()

# A simple mutex to prevent overlapping prints
_print_lock = threading.Lock()

def normalize(x): return "" if pd.isna(x) else str(x).strip()
def round_to_8(n): return (n // 8) * 8

def open_local_image(path: str) -> Image.Image:
    img = Image.open(path)
    # normalize transparency: paste on white if needed
    if img.mode in ("P", "LA", "RGBA"):
        img = img.convert("RGBA")
        bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
        img = Image.alpha_composite(bg, img).convert("RGB")
    elif img.mode != "RGB":
        img = img.convert("RGB")
    return img

def resize_to_width(img: Image.Image, max_w: int) -> Image.Image:
    # keep aspect ratio; ensure width is byte-aligned
    max_w = round_to_8(max_w)
    if img.width <= max_w:
        return img
    ratio = max_w / float(img.width)
    h = max(1, int(round(img.height * ratio)))
    return img.resize((max_w, h), Image.LANCZOS)

def to_bw_dither(img: Image.Image) -> Image.Image:
    # Floyd–Steinberg (less heat than threshold)
    return img.convert("1")

def print_image_safe(p: Usb, img: Image.Image, fragment_h: int = 192, pause: float = 0.05):
    """
    Send a 1-bit image to printer in small vertical chunks
    to avoid buffer/overheat errors and USB pipe stalls.
    """
    if img.width % 8 != 0:
        img = img.resize((round_to_8(img.width), img.height), Image.NEAREST)

    top = 0
    while top < img.height:
        tile = img.crop((0, top, img.width, min(top + fragment_h, img.height)))
        p.image(tile)
        time.sleep(pause)  # tiny breather
        top += fragment_h

def do_print():
    # 1) read CSV and pick random row
    df = pd.read_csv(CSV_PATH)
    for col in ["Place Name", "Description", "QR Image Path", "time estimation"]:
        if col not in df.columns:
            raise ValueError(f"CSV missing required column: {col}")
    row = df.sample(1, random_state=random.randrange(1_000_000)).iloc[0]

    place = normalize(row["Place Name"]).upper()
    desc  = normalize(row["Description"])
    qrpth = normalize(row["QR Image Path"])
    est   = normalize(row["time estimation"])

    # 2) prepare images (best effort)
    qr_img = None
    if qrpth and os.path.exists(qrpth):
        try:
            qr_img = open_local_image(qrpth)
            qr_img = resize_to_width(qr_img, min(QR_MAX_WIDTH, PAPER_WIDTH_DOTS - 32))
            qr_img = to_bw_dither(qr_img)
        except Exception:
            qr_img = None

    logo_img = None
    if LOGO_PATH and os.path.exists(LOGO_PATH):
        try:
            logo_img = open_local_image(LOGO_PATH)
            logo_img = resize_to_width(logo_img, PAPER_WIDTH_DOTS)
            logo_img = to_bw_dither(logo_img)
        except Exception:
            logo_img = None

    # 3) connect printer
    p = Usb(VENDOR_ID, PRODUCT_ID, **USB_KWARGS)
    p.hw("init")

    # 4) ticket text
    p.set(align="center", bold=True, width=2, height=2)
    p.text("TICKET TO FUN\n")
    p.set(align="center", bold=False, width=1, height=1)
    p.text("-" * 32 + "\n")

    p.set(align="center", bold=True)
    p.text(place + "\n")
    if est:
        p.text(f"EST TIME: {est.upper()}\n")
    p.set(bold=False)
    p.text("\n")
    if desc:
        p.set(align="center")
        p.text(desc + "\n\n")

    # 5) QR image (safe send)
    if qr_img is not None:
        p.set(align="center")
        p.text("Scan the QR code for\n")
        p.text("directions via public transit\n")
        print_image_safe(p, qr_img)
        p.text("\n")

    # 6) logo (optional, safe send)
    if logo_img is not None:
        p.set(align="center")
        print_image_safe(p, logo_img)

    # 7) finish
    p.text("\n")
    p.cut(mode="PART")

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/print")
def print_now():
    # simple concurrency guard
    if not _print_lock.acquire(blocking=False):
        # already printing
        if request.headers.get("Accept", "").lower().startswith("application/json"):
            return jsonify({"ok": False, "error": "Printer busy. Try again in a moment."}), 409
        flash("Printer is busy. Try again in a moment.", "warning")
        return redirect(url_for("index"))

    try:
        do_print()
        if request.headers.get("Accept", "").lower().startswith("application/json"):
            return jsonify({"ok": True})
        flash("Printed successfully.", "success")
        return redirect(url_for("index"))
    except Exception as e:
        # report full error
        msg = f"Print failed: {type(e).__name__}: {e}"
        if request.headers.get("Accept", "").lower().startswith("application/json"):
            return jsonify({"ok": False, "error": msg}), 500
        flash(msg, "danger")
        return redirect(url_for("index"))
    finally:
        _print_lock.release()

@app.get("/healthz")
def healthz():
    # just a trivial liveness
    return {"status": "ok"}

if __name__ == "__main__":
    # For local dev: flask runs single-process; good enough for USB printer
    # Use: python printer_app.py
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "4000")), debug=True)