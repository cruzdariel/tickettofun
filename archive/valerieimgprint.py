#!/usr/bin/env python3
from PIL import Image, ImageOps
from escpos.printer import Usb
from usb.core import USBError

# ==== EDIT THESE ====
IMAGE_PATH  = '/Users/dariel/Downloads/Screenshot 2025-08-28 at 3.48.33 PM.png'
VENDOR_ID   = 0x04B8       # Epson
PRODUCT_ID  = 0x0202       # Your model's PID (change if needed)
PAPER_WIDTH = 405          # Try 384 first; bump to 448/512 if stable
# =====================

def prep(path, width):
    img = Image.open(path)
    w, h = img.size
    scale = width / float(w)
    img = img.resize((width, max(1, int(h * scale))), Image.LANCZOS)
    # Dither to 1-bit; border helps avoid edge clip
    img = img.convert("1")
    img = ImageOps.expand(img, border=2, fill=255)
    return img

def main():
    img = prep(IMAGE_PATH, PAPER_WIDTH)

    p = Usb(VENDOR_ID, PRODUCT_ID, timeout=45000)  # long timeout for big images
    p.hw("init")
    p.set(align="center")

    # --- CRITICAL: kill line spacing so no blank rows sneak in ---
    # ESC 3 n  -> set line spacing to n dots (0 = tightest)
    p._raw(b"\x1B\x33\x00")

    try:
        # Single graphics-raster; no manual slicing, no extra newlines
        p.image(img, impl="graphics")
    except USBError:
        # Fallback: internal raster fragmentation (still no added linefeeds)
        p.image(img, impl="bitImageRaster", fragment_height=200)

    # Restore a sane line spacing (24 dots is common default)
    p._raw(b"\x1B\x33\x18")

    # Feed a little and cut
    p._raw(b"\n\n")
    p.cut()

if __name__ == "__main__":
    main()
