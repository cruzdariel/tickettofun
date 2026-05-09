# How to Use main.py - Transit Receipt Printer

## Overview

`main.py` is a thermal receipt printer application designed for UCTEE (UChicago Transit Exploration Enthusiasts). It creates a fun, interactive kiosk that prints personalized "Ticket to Fun" receipts with random Chicago places for students to explore via public transit.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Initial Setup](#initial-setup)
3. [Configuration](#configuration)
4. [Running the Application](#running-the-application)
5. [Using the Web Interface](#using-the-web-interface)
6. [Admin Functions](#admin-functions)
7. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Hardware

- **Thermal Receipt Printer**: Epson TM-T20II or compatible USB thermal printer
  - Vendor ID: `0x04B8`
  - Product ID: `0x0202`
- USB cable to connect printer to computer
- Computer running macOS, Linux, or Windows

### Software Dependencies

Install the required Python packages:

```bash
pip install python-escpos pillow requests pandas nicegui
```

### Required Files

Ensure these files exist in your project directory:

- `items.csv` - CSV file with places/activities data
- `logo.jpeg` - UCTEE logo image
- `tickettofun.jpeg` - Header image for tickets
- `static/Default.png` - Blue idle screen image
- `static/Go.png` - Green success screen image
- `static/Stop.png` - Red error screen image
- `static/Processing.png` - Processing/loading screen image
- `static/ventra.mp3` - Success sound effect
- `static/ventraSTOP.mp3` - Error sound effect

---

## Initial Setup

### 1. Prepare the CSV File

Create an `items.csv` file with the following columns:

```csv
Place/Activity Name,Description,Commute ETA,QR Image Path URL
MILLENNIUM PARK,Beautiful downtown park with Cloud Gate sculpture,15 MINUTES,https://example.com/qr1.png
FIELD MUSEUM,World-class natural history museum,25 MINUTES,https://example.com/qr2.png
```

**Column Details:**

- `Place/Activity Name`: Name of the location (will be printed in large text)
- `Description`: Brief description of the place
- `Commute ETA`: Estimated travel time from campus
- `QR Image Path URL`: URL or local path to QR code image (for transit directions)

### 2. Set Up Printer Connection

1. Connect your thermal printer via USB
2. Verify the printer is detected:
  ```bash
   # On macOS/Linux
   lsusb | grep 04b8
  ```
3. Ensure you have proper USB permissions (may need to run as administrator/sudo)

### 3. Configure File Paths

Edit the configuration section at the top of `main.py` (lines 9-18) if needed:

```python
PLACES_CSV = "items.csv"  # Path to your places CSV
LOGO_PATH = "/path/to/your/logo.jpeg"
HEADER_PATH = "/path/to/your/tickettofun.jpeg"
```

---

## Configuration

### Key Configuration Variables (Lines 9-28)

```python
# Data source
PLACES_CSV = "items.csv"  # CSV file with places

# Printer settings
VENDOR_ID = 0x04B8   # Epson printer vendor ID
PRODUCT_ID = 0x0202  # Epson TM-T20II product ID
MAX_DOTS = 512       # Maximum printer width in dots

# Image paths
LOGO_PATH = "/Users/dariel/Projects/transitreciept/logo.jpeg"
HEADER_PATH = "/Users/dariel/Projects/transitreciept/tickettofun.jpeg"

# UI images
IDLE_IMG = 'static/Default.png'      # Blue welcome screen
GO_IMG = 'static/Go.png'             # Green success screen
STOP_IMG = 'static/Stop.png'         # Red error screen
PROCESSING_IMG_PATH = "static/Processing.png"  # Loading screen

# Sound effects
VENTRA_SOUND = "static/ventra.mp3"         # Success sound
VENTRA_STOP_SOUND = "static/ventraSTOP.mp3"  # Error sound
```

### Customization Options

- **Printer**: If using a different printer model, update `VENDOR_ID` and `PRODUCT_ID`
- **Images**: Replace logo and header images with your own branding
- **Sounds**: Swap audio files for different sound effects
- **Club Info**: Update text in `print_ticket()` function (lines 128-137)

---

## Running the Application

### Start the Application

```bash
python main.py
```

The application will start a local web server. You'll see output like:

```
NiceGUI ready to go on http://localhost:8080
```

### Access the Interface

Open a web browser and navigate to:

- **Main kiosk**: `http://localhost:8080/`
- **Admin panel**: `http://localhost:8080/admin`

### Network Access

To access from other devices on the same network:

1. Find your computer's IP address
2. Navigate to `http://YOUR_IP:8080/` from another device

---

## Using the Web Interface

### Main Kiosk Interface (`/`)

The main interface simulates a Ventra card reader with a fun, interactive design:

**Step-by-Step User Flow:**

1. **Idle State**: The screen displays a blue "Ticket to Fun" image
2. **User Input**:
  - Enter CNET ID in the text field
  - Select year (1st, 2nd, 3rd, 4th, or Grad) from dropdown
3. **Tap to Print**: Click the invisible circular button area (bottom center)
4. **Processing**: Screen turns to processing image while ticket prints
5. **Success/Error**:
  - **Success** (Green): Plays success sound, shows green screen
  - **Error** (Red): Plays error sound, shows red screen with error message
6. **Auto-Reset**: After 2 seconds, screen returns to idle state

### Validation Rules

- CNET ID cannot be blank
- Year must be selected
- Both fields are required before printing

### Data Persistence

All submissions are logged to `cnet_submissions.txt` in the format:

```
cnet_id,year
jdoe,2nd
asmith,1st
```

---

## Admin Functions

### Admin Panel (`/admin`)

Access the admin panel at `http://localhost:8080/admin` for testing and bulk printing:

#### Available Functions:

1. **Print Admin Ticket**
  - Prints a single test ticket with CNET ID "AN AMAZING MAROON!"
  - Useful for testing printer connectivity and ticket design
2. **Print 50 Tickets**
  - Prints 50 consecutive tickets (all with test CNET ID)
  - Useful for preparing tickets in advance
  - **Warning**: Ensure you have enough receipt paper!

### When to Use Admin Functions

- **Testing**: Verify printer setup before an event
- **Demo**: Show ticket design without user interaction
- **Bulk Printing**: Pre-print tickets for distribution
- **Troubleshooting**: Diagnose printer or formatting issues

---

## Troubleshooting

### Printer Issues

**Problem: "No printer found" or USB error**

- Verify printer is powered on and connected via USB
- Check USB cable connection
- Confirm printer vendor/product IDs match your model:
  ```bash
  lsusb  # Linux/macOS
  ```
- Try running with elevated permissions:
  ```bash
  sudo python main.py
  ```

**Problem: Printer prints blank receipts**

- Check paper is loaded correctly (thermal side facing print head)
- Verify images exist at specified paths
- Check image file formats (should be JPEG/PNG)

**Problem: Images are cut off or distorted**

- Adjust `MAX_DOTS` setting (typically 384 or 512 for most thermal printers)
- Images are automatically resized, but source images should be reasonable quality

### Application Issues

**Problem: Web interface won't load**

- Verify no other application is using port 8080
- Check firewall settings
- Try accessing via `http://127.0.0.1:8080/`

**Problem: CSV errors**

- Ensure `items.csv` exists in the project directory
- Verify CSV has all required columns
- Check for empty rows or malformed data
- Ensure proper encoding (UTF-8)

**Problem: QR codes don't print**

- Verify URLs in CSV are accessible
- Check network connectivity if using remote URLs
- Try using local file paths instead of URLs
- Ensure QR code images are readable (not corrupted)

**Problem: Sounds don't play**

- Verify audio files exist in `static/` directory
- Check browser audio permissions
- Test with volume turned up
- Try different audio file formats (MP3 should work in most browsers)

### File Path Issues

**Problem: Images or CSV not found**

```python
# Use absolute paths or verify working directory
import os
print(os.getcwd())  # Check current directory
```

**Solution**: Update paths in configuration to absolute paths:

```python
PLACES_CSV = "/full/path/to/items.csv"
LOGO_PATH = "/full/path/to/logo.jpeg"
```

### Permission Issues

**Problem: Can't write to `cnet_submissions.txt`**

- Ensure write permissions in project directory
- Check disk space
- Verify directory is not read-only

---

## Tips & Best Practices

### For Events

1. **Pre-test**: Print test tickets 30 minutes before your event
2. **Paper Stock**: Keep extra thermal paper rolls on hand
3. **Network**: Use a wired connection for reliability
4. **Fullscreen**: Press F11 in browser for kiosk-mode experience
5. **Submissions**: Regularly backup `cnet_submissions.txt` file

### For Development

1. **Testing**: Use admin panel to avoid filling up submissions log
2. **CSV Updates**: Application reads CSV each time, so you can update places without restarting
3. **UI Tweaks**: Modify `static/` images to change look and feel
4. **Sound**: Replace audio files to customize experience

### Maintenance

- **Clean printer** regularly (thermal print head)
- **Monitor logs** in `cnet_submissions.txt` for analytics
- **Update CSV** with seasonal or new locations
- **Backup images** and configuration files

---

## Technical Details

### How It Works

1. **Random Selection**: `select_place()` randomly picks a row from CSV
2. **Image Processing**: Images are auto-resized to printer width using PIL
3. **Printing**: ESC/POS commands sent to thermal printer via USB
4. **Web UI**: NiceGUI provides reactive, async web interface
5. **Async Operations**: Printing happens in background thread to keep UI responsive

### File Structure

```
transitreciept/
├── main.py                    # Main application
├── items.csv                  # Places database
├── logo.jpeg                  # Club logo
├── tickettofun.jpeg          # Header image
├── cnet_submissions.txt      # Auto-generated log
└── static/
    ├── Default.png           # Idle screen
    ├── Go.png                # Success screen
    ├── Stop.png              # Error screen
    ├── Processing.png        # Loading screen
    ├── ventra.mp3            # Success sound
    └── ventraSTOP.mp3        # Error sound
```

---

