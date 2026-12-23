from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QStackedWidget, QMessageBox)
from app.ui.theme import STYLE
from app.auth.permissions import ROLE_ADMIN, ROLE_SUPERVISOR

class MainWindow(QMainWindow):
    def __init__(self, user, login_window):
        super().__init__()
        self.user, self.login_window = user, login_window
        self.setWindowTitle("Pastelaria PDV")
        self.resize(1180, 740)
        self.setStyleSheet(STYLE)
        central = QWidget(); outer = QVBoxLayout(central)
        header = QHBoxLayout()
        brand = QLabel("PASTELARIA  /  PDV"); brand.setStyleSheet("font-size:18px;font-weight:800;color:#172B46")
        who = QLabel(f"{user['full_name']}  •  {user['role']}")
        logout = QPushButton("Sair"); logout.clicked.connect(self.logout)
        header.addWidget(brand); header.addStretch(); header.addWidget(who); header.addWidget(logout)
        outer.addLayout(header)
        body = QHBoxLayout()
        nav = QVBoxLayout()
        self.stack = QStackedWidget()
        self.add_page(nav, "Ponto de venda", self.pos_page())
        if user["role"] in (ROLE_ADMIN, ROLE_SUPERVISOR):
            self.add_page(nav, "Produtos", self.products_page())
            self.add_page(nav, "Usuários", self.users_page())
        body.addLayout(nav, 1); body.addWidget(self.stack, 5)
        outer.addLayout(body); self.setCentralWidget(central)

    def add_page(self, nav, label, page):
        btn = QPushButton(label)
        btn.clicked.connect(lambda: self.stack.setCurrentWidget(page))
        nav.addWidget(btn); self.stack.addWidget(page)
        if self.stack.count() == 1: self.stack.setCurrentWidget(page)

    def pos_page(self):
        from app.ui.pos import POSPage
        return POSPage(self.user)

    def products_page(self):
        from app.ui.products import ProductsPage
        return ProductsPage(self.user)

    def users_page(self):
        from app.ui.users import UsersPage
        return UsersPage(self.user)

    def logout(self):
        self.close()
        self.login_window.refresh_users()
        self.login_window.show()

    def closeEvent(self, event):
        if self.login_window.isVisible() is False:
            self.login_window.show()
        event.accept()
