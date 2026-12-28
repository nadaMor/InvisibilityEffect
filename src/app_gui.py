
import sys
import cv2
import numpy as np

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel,
    QPushButton, QVBoxLayout, QHBoxLayout,
    QFrame, QProgressBar, QMessageBox
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QImage, QPixmap

from color_detection import detect_red_cloak
from image_composition import make_invisible


class InvisibilityApp(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Cloak Studio")
        self.setMinimumSize(1100, 720)

        # Application state
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

        if not self.cap.isOpened():
            raise RuntimeError("Cannot access webcam")

        self.background = None
        self.frames = []
        self.is_capturing = False
        self.cloak_enabled = False
        self.current_result = None

        self.setup_ui()
        self.setup_camera()

    # ---------------- UI ----------------

    def setup_ui(self):

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #211A18;
                color: #F5E6C8;
                font-family: "Georgia";
                font-size: 13px;
            }

            QFrame#panel {
                background-color: #30211F;
                border: 1px solid #79502D;
                border-radius: 14px;
            }

            QLabel#title {
                font-family: "Georgia";
                font-size: 25px;
                font-weight: bold;
                color: #D3A625;
            }

            QLabel#subtitle {
                color: #C5A77B;
                font-size: 11px;
            }

            QLabel#section {
                color: #D3A625;
                font-weight: bold;
                font-size: 12px;
            }

            QLabel#preview {
                background-color: #130F0E;
                border-radius: 10px;
                color: #C5A77B;
            }

            QPushButton {
                background-color: #56302B;
                border: 1px solid #79502D;
                border-radius: 9px;
                padding: 12px;
                color: #F5E6C8;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #793B32;
                border: 1px solid #D3A625;
            }

            QPushButton#primary {
                background-color: #740001;
                border: 1px solid #D3A625;
                color: #F5E6C8;
            }

            QPushButton#primary:hover {
                background-color: #AE0001;
            }

            QPushButton:disabled {
                background-color: #352A27;
                color: #88796C;
            }

            QProgressBar {
                background-color: #49332D;
                border: none;
                border-radius: 5px;
                height: 8px;
            }

            QProgressBar::chunk {
                background-color: #D3A625;
                border-radius: 5px;
            }

        """)

        central = QWidget()
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(25, 20, 25, 20)
        root.setSpacing(18)

        # HEADER
        header = QHBoxLayout()

        title_layout = QVBoxLayout()

        title = QLabel("✦ INVISIBILITY CLOAK ✦")
        title.setObjectName("title")

        subtitle = QLabel(
            "COMPUTER VISION LAB  /  INVISIBILITY PROJECT"
        )
        subtitle.setObjectName("subtitle")

        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        header.addLayout(title_layout)
        header.addStretch()

        self.camera_status = QLabel("● CAMERA ONLINE")
        self.camera_status.setStyleSheet(
            "color: #55D6A0; font-weight: bold;"
        )

        header.addWidget(self.camera_status)
        root.addLayout(header)

        # MAIN CONTENT
        content = QHBoxLayout()
        content.setSpacing(18)

        # LEFT: CAMERA PREVIEW
        left = QVBoxLayout()

        preview_panel = QFrame()
        preview_panel.setObjectName("panel")

        preview_layout = QVBoxLayout(preview_panel)
        preview_layout.setContentsMargins(16, 16, 16, 16)

        preview_header = QHBoxLayout()

        preview_title = QLabel("LIVE PREVIEW")
        preview_title.setObjectName("section")

        self.preview_status = QLabel("● LIVE")
        self.preview_status.setStyleSheet(
            "color: #55D6A0; font-weight: bold;"
        )

        preview_header.addWidget(preview_title)
        preview_header.addStretch()
        preview_header.addWidget(self.preview_status)

        preview_layout.addLayout(preview_header)

        self.camera_label = QLabel("Initializing camera...")
        self.camera_label.setObjectName("preview")
        self.camera_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.camera_label.setMinimumSize(600, 390)

        preview_layout.addWidget(self.camera_label)

        self.resolution_label = QLabel("Waiting for camera...")
        self.resolution_label.setObjectName("subtitle")

        preview_layout.addWidget(self.resolution_label)

        left.addWidget(preview_panel)

        # MASK PREVIEW
        mask_panel = QFrame()
        mask_panel.setObjectName("panel")

        mask_layout = QVBoxLayout(mask_panel)

        mask_title = QLabel("DETECTION MASK")
        mask_title.setObjectName("section")

        self.mask_label = QLabel("Mask preview will appear here")
        self.mask_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.mask_label.setMinimumHeight(110)
        self.mask_label.setStyleSheet(
            "background-color: #090A10; border-radius: 8px;"
            "color: #77788B;"
        )

        mask_layout.addWidget(mask_title)
        mask_layout.addWidget(self.mask_label)

        left.addWidget(mask_panel)

        content.addLayout(left, 3)

        # RIGHT: CONTROL PANEL
        sidebar = QFrame()
        sidebar.setObjectName("panel")
        sidebar.setFixedWidth(290)

        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(18, 20, 18, 20)
        side_layout.setSpacing(13)

        controls_title = QLabel("CONTROL CENTER")
        controls_title.setObjectName("section")
        side_layout.addWidget(controls_title)

        self.capture_button = QPushButton(
            "📷   Capture Background"
        )
        self.capture_button.clicked.connect(
            self.start_background_capture
        )
        side_layout.addWidget(self.capture_button)

        self.progress = QProgressBar()
        self.progress.setRange(0, 30)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        side_layout.addWidget(self.progress)

        self.progress_label = QLabel(
            "No background captured"
        )
        self.progress_label.setObjectName("subtitle")
        side_layout.addWidget(self.progress_label)

        self.effect_button = QPushButton(
            "✦   Activate Cloak"
        )
        self.effect_button.setObjectName("primary")
        self.effect_button.setEnabled(False)
        self.effect_button.clicked.connect(
            self.toggle_cloak
        )
        side_layout.addWidget(self.effect_button)

        side_layout.addSpacing(15)

        settings_title = QLabel("SYSTEM STATUS")
        settings_title.setObjectName("section")
        side_layout.addWidget(settings_title)

        self.background_status = QLabel(
            "Background: Not captured"
        )
        self.detection_status = QLabel(
            "Detection: Waiting"
        )
        self.effect_status = QLabel(
            "Effect: Disabled"
        )

        for label in [
            self.background_status,
            self.detection_status,
            self.effect_status
        ]:
            label.setStyleSheet("color: #A4A4B8;")
            side_layout.addWidget(label)

        side_layout.addSpacing(15)

        tools_title = QLabel("TOOLS")
        tools_title.setObjectName("section")
        side_layout.addWidget(tools_title)

        self.screenshot_button = QPushButton(
            "▣   Take Screenshot"
        )
        self.screenshot_button.setEnabled(False)
        self.screenshot_button.clicked.connect(
            self.take_screenshot
        )
        side_layout.addWidget(self.screenshot_button)

        side_layout.addStretch()

        footer = QLabel("INVISIBILITY CLOAK  •  VERSION 1.0")
        footer.setObjectName("subtitle")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        side_layout.addWidget(footer)

        content.addWidget(sidebar)
        root.addLayout(content)

    # ---------------- CAMERA ----------------

    def setup_camera(self):

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)

    def update_frame(self):

        ret, frame = self.cap.read()

        if not ret:
            return

        # Horizontal flip: mirror effect
        frame = cv2.flip(frame, 1)

        # Collect frames without blocking the GUI
        if self.is_capturing:

            self.frames.append(frame.copy())

            count = len(self.frames)
            self.progress.setValue(count)
            self.progress_label.setText(
                f"Capturing background: {count}/30"
            )

            if count >= 30:
                self.background = np.median(
                    self.frames, axis=0
                ).astype(np.uint8)

                self.frames.clear()
                self.is_capturing = False

                self.progress_label.setText(
                    "Background captured successfully!"
                )

                self.background_status.setText(
                    "Background: Ready ✓"
                )

                self.capture_button.setEnabled(True)
                self.effect_button.setEnabled(True)
                self.screenshot_button.setEnabled(True)

                self.capture_button.setText(
                    "📷   Recapture Background"
                )

        # Apply invisibility effect
        display_frame = frame.copy()

        if self.cloak_enabled and self.background is not None:

            mask = detect_red_cloak(frame)

            result = make_invisible(
                frame, self.background, mask
            )

            display_frame = result

            self.show_mask(mask)

            self.detection_status.setText(
                "Detection: Active"
            )

            self.current_result = result.copy()

        else:
            self.current_result = frame.copy()

            if self.cloak_enabled:
                pass
            else:
                self.mask_label.setText(
                    "Activate cloak to view mask"
                )

        self.show_image(
            display_frame, self.camera_label
        )

        self.resolution_label.setText(
            f"{frame.shape[1]} × {frame.shape[0]}  |  "
            "Live camera feed"
        )

    # ---------------- IMAGE DISPLAY ----------------

    def show_image(self, frame, label):

        rgb = cv2.cvtColor(
            frame, cv2.COLOR_BGR2RGB
        )

        height, width, channels = rgb.shape

        image = QImage(
            rgb.data,
            width,
            height,
            channels * width,
            QImage.Format.Format_RGB888
        ).copy()

        pixmap = QPixmap.fromImage(image)

        label.setPixmap(
            pixmap.scaled(
                label.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        )

    def show_mask(self, mask):

        image = QImage(
            mask.data,
            mask.shape[1],
            mask.shape[0],
            mask.strides[0],
            QImage.Format.Format_Grayscale8
        ).copy()

        pixmap = QPixmap.fromImage(image)

        self.mask_label.setPixmap(
            pixmap.scaled(
                self.mask_label.size(),
                Qt.AspectRatioMode.KeepAspectRatio
            )
        )

    # ---------------- CONTROLS ----------------

    
    def start_background_capture(self):

        self.cloak_enabled = False

        self.effect_button.setText("✦ Activate Cloak")
        self.effect_status.setText("Effect: Disabled")

        # Reset previous background
        self.background = None
        self.frames = []

        # Start a fresh capture
        self.is_capturing = True

        self.progress.setValue(0)
        self.progress_label.setText(
            "Capturing new background..."
        )

        self.capture_button.setEnabled(False)
        self.effect_button.setEnabled(False)
        self.screenshot_button.setEnabled(False)

        self.background_status.setText(
            "Background: Capturing..."
    )


    def toggle_cloak(self):

        if self.background is None:
            return

        self.cloak_enabled = not self.cloak_enabled

        if self.cloak_enabled:

            self.effect_button.setText(
                "■   Deactivate Cloak"
            )

            self.effect_status.setText(
                "Effect: Active"
            )

        else:

            self.effect_button.setText(
                "✦   Activate Cloak"
            )

            self.effect_status.setText(
                "Effect: Disabled"
            )

            self.detection_status.setText(
                "Detection: Waiting"
            )

        self.mask_label.clear()

    def take_screenshot(self):

        if self.current_result is None:
            return

        filename = "cloak_screenshot.png"

        success = cv2.imwrite(
            filename, self.current_result
        )

        if success:
            self.progress_label.setText(
                f"Screenshot saved: {filename}"
            )

    # ---------------- CLEANUP ----------------

    def closeEvent(self, event):

        self.timer.stop()
        self.cap.release()

        event.accept()


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = InvisibilityApp()
    window.show()

    sys.exit(app.exec())
