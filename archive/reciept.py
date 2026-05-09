# simple_receipt.py
from escpos.printer import Usb
from datetime import datetime

VENDOR_ID  = 0x04B8  # change to your printer
PRODUCT_ID = 0x0202
CHARS = 42  # 42 for 80mm, 32 for 58mm

def lr(left, right):
    left, right = str(left), str(right)
    space = CHARS - len(left) - len(right)
    return left + " " * max(space, 1) + right + "\n"

p = Usb(VENDOR_ID, PRODUCT_ID)
p.set(font="a", align="left")

# Header
p.set(align="center", bold=True)
p.text("Welcome to Chick-fil-A\n")
p.set(bold=False)
p.text("Virginia Commonwealth University\nRichmond, VA\n\n")

# Meta
p.set(bold=True); p.text("CUSTOMER COPY\n"); p.set(bold=False)
ts = datetime(2021,12,18,11,27,46)
p.text(ts.strftime("%m/%d/%Y %I:%M:%S %p") + "\nDRIVE THRU\n\n")

# Order info
p.set(align="left")
p.text(lr("Order Number:", "162969"))
p.text(lr("Guest:", "Lscott 2") + "\n")

# Items (just fixed-width spacing)
p.text("  1 8 pc. Nugget".ljust(CHARS-6) + "5.99\n")
p.text("  1 Frozen Diet Lemonade".ljust(CHARS-6) + "8.92\n\n")

# Totals
p.text(lr("Sub. Total:", "$14.91"))
p.text(lr("Tax:", "$0.00"))
p.text(lr("Total:", "$14.91") + "\n")

# Payment
p.text(lr("Change", "$0.00"))
p.text(lr("Mastercard 0872:", "$14.91"))
p.text(lr("Register:57", "Tran Seq No: 162969"))
p.text("Cashier:Natalie\n")
p.text("It was a pleasure serving you today!\nHave a wonderful day.\n")
p.text("one.chick-fil-a.com/forgot2scan\n\n")

# Footer time
p.set(align="center")
p.text(ts.strftime("Dec %d %Y %I:%M %p") + "\n\n")
p.set(align="left")

# Card block
p.text(lr("Card Number", ": ************8884"))
p.text(lr("Card Type", ": MASTER CARD"))
p.text(lr("Approval", ": 01365P"))
p.text(lr("AID", ": A0000000041010") + "\n")

p.cut()
p.close()
