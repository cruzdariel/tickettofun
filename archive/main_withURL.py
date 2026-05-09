from escpos.printer import Usb
from PIL import Image
from io import BytesIO
import requests
import pandas as pd
from nicegui import ui

PLACES_CSV = "https://docs.google.com/spreadsheets/d/1OtTqDjuAetPvMbmhQfXs6YdbdvmbBvyvVpg1bhkkAXM/export?format=csv&gid=0"
VENDOR_ID  = 0x04B8
PRODUCT_ID = 0x0202
MAX_DOTS   = 512           
LOGO_PATH  = "/Users/dariel/Projects/transitreciept/logo.jpeg"  # or None
HEADER_PATH = "/Users/dariel/Projects/transitreciept/tickettofun.jpeg"
INFO_SESSION_DATE = "October 1st, 2024 at 7 PM"
INFO_SESSION_LOCATION = "Reynolds 201"

def _get_image_from_url(url, timeout=10):
    if not url:
        return None
    r = requests.get(url, timeout=timeout)
    r.raise_for_status()
    img = Image.open(BytesIO(r.content)).convert("RGB")
    return _prep_for_printer(img)

def _prep_for_printer(img, max_width=MAX_DOTS):
    if img is None:
        return None
    w, h = img.size
    if w > max_width:
        r = max_width / float(w)
        img = img.resize((max_width, max(1, int(h * r))), Image.LANCZOS)
    # binarize for stability
    return img.convert("L").point(lambda p: 255 if p > 128 else 0, mode="1")

def _prep_logo_width(img, target_width=412):
    """
    Resize logo image to a specific width (nearest multiple of 8),
    keep aspect ratio, and convert to 1-bit for ESC/POS.
    """
    if img is None:
        return None

    # force width to multiple of 8
    target_width = (target_width // 8) * 8

    w, h = img.size
    ratio = target_width / float(w)
    new_h = max(1, int(h * ratio))

    img = img.resize((target_width, new_h), Image.LANCZOS)

    # binarize (black/white) for stable printing
    return img.convert("L").point(lambda p: 255 if p > 128 else 0, mode="1")

def select_place():
    df = pd.read_csv(PLACES_CSV)
    if df.empty:
        raise ValueError("Places CSV is empty.")
    row = df.sample(n=1).iloc[0]

    place = str(row["Place/Activity Name"]).strip().upper()
    desc  = str(row["Description"]).strip()
    est   = str(row["Commute ETA"]).strip().upper()
    qrurl = str(row["QR Image Path URL"]).strip()
    qrimg = _get_image_from_url(qrurl)

    return place, desc, est, qrimg

def print_ticket(cnet=None):
    PLACE, DESC, EST, QRIMG = select_place()

    p = Usb(VENDOR_ID, PRODUCT_ID)
    p.hw("init")

    # Header
    p.set(align="center", bold=True, width=2, height=2)
    p.text("-" * 40 + "\n")
    header = Image.open(HEADER_PATH).convert("RGB")
    header = _prep_logo_width(header, target_width=495)
    p.set(align="center")
    p.image(header)
    
    p.text(f"\nFOR {cnet.upper()}\n")
    p.set(align="center", bold=False, width=1, height=1)
    p.text("-" * 40 + "\n\n")

    # Place
    if PLACE:
        p.set(align="center", bold=True, width=1, height=5)
        p.text(PLACE + "\n")

    # Estimated time
    if EST:
        p.set(bold=False)
        p.text(f"EST TIME: {EST}\n")
    p.text("\n")

    # Description
    if DESC:
        p.set(align="center")
        p.text(DESC + "\n\n")

    # QR image
    if QRIMG is not None:
        p.set(align="center")
        p.text("Scan the QR code for\n")
        p.text("directions via public transit\n")
        p.image(QRIMG)   # already scaled & 1-bit
        p.text("\n\n")

    # Logo (optional)
    if LOGO_PATH:
        try:
            logo = Image.open(LOGO_PATH).convert("RGB")
            logo = _prep_logo_width(logo)
            if logo:
                p.set(align="center")
                p.image(logo)
        except Exception:
            pass

    p.text("\n")
    p.text("UCTEE hosts trips to places like these\n")
    p.text("and so much more! If you love planes,\n")
    p.text("trains, buses, bikes, and anything keeping\n")
    p.text("Chicago moving then our club is for you.\n\n")

    p.text("Come to our information session on\n")
    p.text(f"{INFO_SESSION_DATE} in {INFO_SESSION_LOCATION}!\n\n")

    p.set(align="center", bold=True, width=2, height=3)
    p.text("RSVP at transit.rso.uchicago.edu\n")

    p.cut(mode="PART")

from nicegui import ui

@ui.page('/')
def main_page():
    # full-page centered container
    with ui.column().style(
        'min-height:100vh; width:100%; display:flex; '
        'align-items:center; justify-content:center;'
    ):
        # content column, centered + nice spacing
        with ui.column().style('align-items:center; text-align:center; gap:0.75rem;'):
            ui.image('/Users/dariel/Projects/transitreciept/logo.jpeg').style('width:min(90vw,32rem); max-width:100%;')
            ui.markdown('### Looking for something to do? We have ideas!')
            ui.markdown('# Express interest and get your ticket to fun')

            cnet_input = ui.input('Enter your CNET ID (example: darielc)', placeholder='Enter CNET ID here') \
                    .style('width:min(90vw,28rem)')
            
            year_dropdown = ui.select(
                options=["First Year", "Second Year", "Third Year", "Fourth Year", "Grad Student"],
                label="Select your year",
            ).style('width:min(90vw,28rem)')
            
            def submit_cnet():
                cnet = (cnet_input.value or '').strip()
                year = year_dropdown.value or ''
                if not cnet:
                    ui.notify('CNET ID cannot be empty', color='negative')
                    return
                if not year:
                    ui.notify('Year must be selected', color='negative')
                    return
                with open('cnet_submissions.txt', 'a') as f:
                    f.write(f'{cnet}, {year}\n')
                try:
                    print_ticket(cnet)
                    ui.notify(f'Ticket printed for {cnet}', color='positive')
                except Exception as e:
                    ui.notify(f'Error printing ticket: {e}', color='negative')

            ui.button('Submit', on_click=submit_cnet).style('min-width:10rem')

@ui.page('/admin')
def admin_page():
    ui.button("Print Admin Ticket", on_click=lambda: print_ticket("AN AMAZING MAROON!"))

ui.run()