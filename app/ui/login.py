from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QComboBox, QLineEdit,
                               QPushButton, QMessageBox, QCheckBox)
from app.services.user_service import list_users, authenticate
from app.ui.theme import STYLE
from app.ui.main_window import MainWindow

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pastelaria PDV — Entrar")
        self.setFixedWidth(390)
        self.setStyleSheet(STYLE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 30, 32, 30)
        title = QLabel("PASTELARIA PDV"); title.setObjectName("heading")
        subtitle = QLabel("Acesse sua conta para iniciar o atendimento")
        self.user = QComboBox()
        self.password = QLineEdit(); self.password.setPlaceholderText("Senha"); self.password.setEchoMode(QLineEdit.Password)
        show = QCheckBox("Mostrar senha")
        show.toggled.connect(lambda checked: self.password.setEchoMode(QLineEdit.Normal if checked else QLineEdit.Password))
        self.error = QLabel(""); self.error.setStyleSheet("color:#B42318")
        login = QPushButton("Entrar"); login.clicked.connect(self.do_login)
        layout.addWidget(title); layout.addWidget(subtitle); layout.addSpacing(16)
        layout.addWidget(QLabel("Usuário")); layout.addWidget(self.user)
        layout.addWidget(QLabel("Senha")); layout.addWidget(self.password)
        layout.addWidget(show); layout.addWidget(self.error); layout.addSpacing(8); layout.addWidget(login)
        self.refresh_users()

    def refresh_users(self):
        self.user.clear()
        for u in list_users(): self.user.addItem(f"{u.full_name} ({u.username})", u.username)

    def do_login(self):
        username = self.user.currentData()
        user = authenticate(username, self.password.text()) if username else None
        if not user:
            self.error.setText("Usuário ou senha inválidos, ou conta inativa.")
            return
        self.window = MainWindow(user, self)
        self.window.show()
        self.hide()
        self.password.clear()
