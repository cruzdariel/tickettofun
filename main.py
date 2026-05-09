from escpos.printer import Usb
from PIL import Image
from io import BytesIO
import requests
import pandas as pd
from nicegui import ui
import asyncio

# ---- CONFIG ----
#PLACES_CSV = "https://docs.google.com/spreadsheets/d/1OtTqDjuAetPvMbmhQfXs6YdbdvmbBvyvVpg1bhkkAXM/export?format=csv&gid=0"
PLACES_CSV = "items.csv"
VENDOR_ID  = 0x04B8
PRODUCT_ID = 0x0202
MAX_DOTS   = 512
LOGO_PATH  = "/Users/dariel/Projects/transitreciept/logo.jpeg"
HEADER_PATH = "/Users/dariel/Projects/transitreciept/tickettofun.jpeg"
INFO_SESSION_DATE = "October 6th, 2025 at 6 PM"
INFO_SESSION_LOCATION = "Cobb 403"

# template images
IDLE_IMG = 'static/Default.png'   # blue: Ticket to fun
GO_IMG   = 'static/Go.png'        # green: Go
STOP_IMG = 'static/Stop.png'      # red: Stop
PROCESSING_IMG_PATH = "static/Processing.png"  # add this

VENTRA_PEND_SOUND = "static/"
VENTRA_SOUND = "static/ventra.mp3"    # your tap sound file
VENTRA_STOP_SOUND = "static/ventraSTOP.mp3"    # your tap sound file

# ---- UTILITIES ----
def _get_image_from_url(path_or_url, timeout=10):
    if not path_or_url:
        return None
    if path_or_url.startswith("http"):
        # remote URL
        r = requests.get(path_or_url, timeout=timeout)
        r.raise_for_status()
        img = Image.open(BytesIO(r.content)).convert("RGB")
    else:
        # local file path
        img = Image.open(path_or_url).convert("RGB")
    return _prep_for_printer(img)
def _prep_for_printer(img, max_width=MAX_DOTS):
    if img is None:
        return None
    w, h = img.size
    if w > max_width:
        r = max_width / float(w)
        img = img.resize((max_width, max(1, int(h * r))), Image.LANCZOS)
    return img.convert("L").point(lambda p: 255 if p > 128 else 0, mode="1")

def _prep_logo_width(img, target_width=412):
    if img is None:
        return None
    target_width = (target_width // 8) * 8
    w, h = img.size
    ratio = target_width / float(w)
    new_h = max(1, int(h * ratio))
    img = img.resize((target_width, new_h), Image.LANCZOS)
    return img.convert("L").point(lambda p: 255 if p > 128 else 0, mode="1")

def select_place():
    df = pd.read_csv(PLACES_CSV)
    if df.empty:
        raise ValueError("Places CSV is empty.")
    row = df.sample(n=1).iloc[0]
    return (str(row["Place/Activity Name"]).strip().upper(),
        str(row["Description"]).strip(),
        str(row["Commute ETA"]).strip().upper(),
        _get_image_from_url(str(row["QR Image Path URL"]).strip()))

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

    p.text("We think this place would be fun for \nyou to visit:\n\n")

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

    p.text("We're so excited to welcome you to campus!\n")
    p.text(f"Follow us on Instagram @uchitransit to stay updated.\n\n")

    p.set(align="center", bold=True, width=2, height=3)
    p.text("Learn more at transit.rso.uchicago.edu\n")

    p.cut(mode="PART")

def print_50_tickets():
    for i in range(50):
        print_ticket("AN AMAZING MAROON!")

# ---- UI ----
# ---- UI ----
@ui.page('/')
def main_page():
    ui.page_title('Ticket to Fun')
    ui.add_head_html('<style>body { background-color:#000000;} img {transition: none !important;} body {overflow: hidden;}</style> ')
    ui.audio(VENTRA_SOUND, autoplay=False).props('id=ventraSound').style('display:none')
    ui.audio(VENTRA_STOP_SOUND, autoplay=False).props('id=ventraSTOPSound').style('display:none')

    # full-page centered flex container
    with ui.column().style(
        'min-height:100vh; width:100%; display:flex; '
        'align-items:center; justify-content:center;'
    ):
        # relative container for template + overlays
        with ui.element('div').style('position:relative; width:90vw; max-width:400px; aspect-ratio:2/3;'):
            template = ui.image(IDLE_IMG).style(
                'position:absolute; top:0; left:0; width:100%; height:100%; object-fit:cover; '
                'border-radius:2rem; overflow:hidden; transition:none;'
            )

            with ui.row().style(
                'position:absolute; bottom:43%; left:50%; transform:translateX(-50%); '
                'width:80%; background:white; font-size:1.2rem;'
            ):
                cnet_input = ui.input('Enter your CNET ID') \
                    .props('autocomplete="off"') \
                    .style('flex:1; text-align:center; background:white; font-size:1.2rem;')

                year_select = ui.select(
                    options=['1st', '2nd', '3rd', '4th', 'Grad'],
                    label='Year'
                ).style('flex:1; text-align:center; background:white; font-size:1.2rem;')

            # invisible tap button overlay (async handler)
            tap_button = ui.button('', on_click=None).style(
                'position:absolute; bottom:9%; left:50%; transform:translateX(-50%); '
                'width:170px; height:170px; border-radius:50%; opacity:0; cursor:pointer;'
            )

    async def reset_screen(delay=2):
        await asyncio.sleep(delay)
        template.source = IDLE_IMG
        cnet_input.value = ''
        year_select.value = None
        tap_button.visible = True


    async def handle_tap():
        cnet = (cnet_input.value or "").strip()
        year = year_select.value

        # validation (stop state, sound, quick reset)
        if not cnet:
            template.source = STOP_IMG
            ui.notify('User error: CNET must not be blank', color='negative')
            ui.run_javascript("document.getElementById('ventraSTOPSound').play();")
            asyncio.create_task(reset_screen())
            return
        if not year:
            template.source = STOP_IMG
            ui.notify('User error: Year must not be blank', color='negative')
            ui.run_javascript("document.getElementById('ventraSTOPSound').play();")
            asyncio.create_task(reset_screen())
            return

        # lock UI + show processing state
        template.source = PROCESSING_IMG_PATH
        tap_button.visible = False

        try:
            # persist submission
            with open('cnet_submissions.txt', 'a') as f:
                f.write(f'{cnet},{year}\n')

            # run printer without blocking UI
            await asyncio.to_thread(print_ticket, cnet)

            # success feedback
            template.source = GO_IMG
            ui.run_javascript("document.getElementById('ventraSound').play();")
            ui.notify(f'Ticket printed for {cnet}', color='positive')

        except Exception as e:
            # error feedback
            template.source = STOP_IMG
            ui.run_javascript("document.getElementById('ventraSTOPSound').play();")
            ui.notify(f'Error printing: {e}', color='negative')

        finally:
            # always schedule reset and re-enable tap
            asyncio.create_task(reset_screen())
            tap_button.enable()

    # attach async handler
    tap_button.on_click(handle_tap)

@ui.page('/admin')
def admin_page():
    ui.button("Print Admin Ticket", on_click=lambda: print_ticket("AN AMAZING MAROON!"))
    ui.button("Print 50 Tickets", on_click=lambda: print_50_tickets())


ui.run()