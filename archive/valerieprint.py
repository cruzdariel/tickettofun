from escpos.printer import Usb

# Your Epson IDs
VENDOR_ID  = 0x04B8
PRODUCT_ID = 0x0202

def main():
    # Ask user for input
    msg = input("Enter text to print: ")

    # Connect to printer
    p = Usb(VENDOR_ID, PRODUCT_ID)

    # Print text
    p.text(msg + "\n")
    p.cut()

if __name__ == "__main__":
    main()
