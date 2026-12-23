from PySide6.QtWidgets import QComboBox, QLineEdit
from app.database.connection import SessionLocal
from app.services.authorization import list_authorizers
from app.ui.components import FormDialog

class AuthorizedDialog(FormDialog):
    """Formulário que termina pedindo a autorização de supervisor ou administrador."""
    def add_authorization(self):
        self.authorizer = self.add_field("Autorizado por", QComboBox())
        with SessionLocal() as db:
            for u in list_authorizers(db):
                self.authorizer.addItem(f"{u.full_name} ({u.username})", u.username)
        self.password = self.add_field("Senha do responsável", QLineEdit())
        self.password.setEchoMode(QLineEdit.Password)

    def credentials(self):
        return self.authorizer.currentData(), self.password.text()
