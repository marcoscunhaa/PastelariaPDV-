import sys
from PySide6.QtWidgets import QApplication, QMessageBox
from app.database.connection import init_db
from app.services.user_service import ensure_initial_admin
from app.ui.login import LoginWindow

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Pastelaria PDV")
    app.setStyle("Fusion")
    try:
        init_db()
        ensure_initial_admin()
    except Exception as error:
        QMessageBox.critical(None, "Não foi possível abrir o sistema", str(error))
        sys.exit(1)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
