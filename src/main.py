import sys
from PySide6.QtWidgets import QApplication
from app_gui import InvisibilityApp

app = QApplication(sys.argv)

window = InvisibilityApp()
window.show()

sys.exit(app.exec())

