import sys
from PySide6.QtWidgets import QApplication
from app.database.connection import init_db
from app.services.user_service import ensure_initial_admin
from app.ui.login import LoginWindow

def main():
    init_db()
    ensure_initial_admin()
    app = QApplication(sys.argv)
    app.setApplicationName("Pastelaria PDV")
    app.setStyle("Fusion")
    window = LoginWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
