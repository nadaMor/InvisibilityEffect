# Invisibility Effect Project

A real-time webcam application that creates an invisibility effect for red objects. The application uses OpenCV to detect red pixels, captures an empty-room background, and replaces detected areas with the matching background image.

## Features

- Live webcam preview with a PySide6 graphical interface
- Automatic red-cloak detection using HSV color thresholds
- Noise removal through morphological mask processing
- Multi-frame median background capture
- Live detection-mask preview
- Optional screenshot export
- Windows webcam support through OpenCV DirectShow

## Requirements

- Windows
- Python 3.10 or newer
- A webcam
- A red-colored cloth or object

The Python dependencies are:

- NumPy
- OpenCV
- PySide6

## Installation

Clone or download the project, then open a terminal in the project folder.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell does not allow virtual-environment activation, enable local script execution for the current session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

## Run the Application

From the project root:

```powershell
python src\main.py
```

Alternatively, run the GUI module directly:

```powershell
python src\app_gui.py
```

## Usage

1. Start the application and allow it to access the webcam.
2. Leave a clear, unobstructed view of the room.
3. Select **Capture Background** and remain outside the camera view for the 30-frame capture.
4. Enter the camera view while holding or wearing the red cloth.
5. Select **Activate Cloak** to replace red areas with the captured background.
6. Use **Take Screenshot** to save the current effect as `cloak_screenshot.png`.
7. Close the window to release the webcam.

For the best effect, use a strongly saturated red cloth and keep the camera and background scene as still as possible.

## Detection Test

The standalone mask test can be run with:

```powershell
python src\test_detection.py
```

Press `Q` to close the test windows.

## Project Structure

```text
invisibility-cloak/
├── src/
│   ├── app_gui.py          # PySide6 interface and application flow
│   ├── color_detection.py  # Red HSV mask detection
│   ├── image_composition.py # Background replacement
│   ├── main.py             # Application entry point
│   └── test_detection.py   # Webcam mask test
├── requirements.txt
└── README.md
```
