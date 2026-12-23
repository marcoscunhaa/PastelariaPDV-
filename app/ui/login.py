from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QComboBox, QLineEdit, QFrame
from app.services.user_service import list_users, authenticate
from app.ui.components import button, label
from app.ui.theme import STYLE, CREAM, MUTED, GOLD, pixmap, icon
from app.ui.main_window import MainWindow

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("page"); self.setAttribute(Qt.WA_StyledBackground)
        self.setWindowTitle("Pastelaria PDV — Entrar")
        self.setFixedSize(900, 580)
        self.setStyleSheet(STYLE)
        root = QHBoxLayout(self); root.setContentsMargins(0, 0, 0, 0); root.setSpacing(0)

        hero = QFrame(); hero.setObjectName("hero"); hero.setFixedWidth(420)
        hero.setStyleSheet("QFrame#hero{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,"
                           "stop:0 #2A0F45, stop:0.55 #8A1F6B, stop:1 #FF5F1F)}"
                           "QFrame#hero QLabel{color:white}")
        left = QVBoxLayout(hero); left.setContentsMargins(44, 44, 44, 44)
        logo = label(""); logo.setPixmap(pixmap("pastel", GOLD, 96))
        brand = label("Pastelaria\nPDV"); brand.setStyleSheet("font-size:46px;font-weight:900")
        tagline = label("Atendimento rápido,\ncaixa sob controle.", wrap=True)
        tagline.setStyleSheet("font-size:18px")
        left.addStretch(); left.addWidget(logo); left.addWidget(brand)
        left.addSpacing(8); left.addWidget(tagline); left.addStretch()
        root.addWidget(hero)

        form = QVBoxLayout(); form.setContentsMargins(64, 56, 64, 56); form.setSpacing(8)
        self.user = QComboBox()
        self.password = QLineEdit(); self.password.setPlaceholderText("Digite sua senha")
        self.password.setEchoMode(QLineEdit.Password)
        self.password.returnPressed.connect(self.do_login)
        eye = self.password.addAction(icon("eye", MUTED), QLineEdit.TrailingPosition)
        eye.setCheckable(True); eye.setToolTip("Mostrar ou ocultar a senha")
        eye.toggled.connect(lambda on: self.password.setEchoMode(QLineEdit.Normal if on else QLineEdit.Password))
        self.error = label("", "error", True); self.error.setMinimumHeight(40)
        login = button("Entrar", icon_name="lock"); login.setMinimumHeight(50)
        login.clicked.connect(self.do_login)

        form.addStretch()
        form.addWidget(label("Bem-vindo!", "heading"))
        form.addWidget(label("Acesse sua conta para iniciar o atendimento", "muted", True))
        form.addSpacing(22)
        form.addWidget(label("Usuário", "field")); form.addWidget(self.user)
        form.addSpacing(8)
        form.addWidget(label("Senha", "field")); form.addWidget(self.password)
        form.addWidget(self.error); form.addWidget(login); form.addStretch()
        root.addLayout(form)
        self.refresh_users()

    def refresh_users(self):
        self.user.clear()
        for u in list_users():
            if u.active: self.user.addItem(f"{u.full_name} ({u.username})", u.username)
        self.error.clear()

    def do_login(self):
        username = self.user.currentData()
        user = authenticate(username, self.password.text()) if username else None
        if not user:
            self.error.setText("Usuário ou senha inválidos, ou conta inativa.")
            self.password.selectAll(); self.password.setFocus()
            return
        self.window = MainWindow(user, self)
        self.window.show()
        self.hide()
        self.password.clear(); self.error.clear()
