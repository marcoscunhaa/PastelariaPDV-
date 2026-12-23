from PySide6.QtCore import QDateTime, QTimer, Qt
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QStackedWidget,
    QFrame, QButtonGroup)
from app.ui.components import button, label
from app.ui.theme import STYLE, GOLD, ROLES, pixmap
from app.auth.permissions import ROLE_ADMIN, ROLE_SUPERVISOR

class MainWindow(QMainWindow):
    def __init__(self, user, login_window):
        super().__init__()
        self.user, self.login_window = user, login_window
        self.setWindowTitle("Pastelaria PDV")
        self.resize(1280, 780); self.setMinimumSize(1100, 660)
        self.setStyleSheet(STYLE)
        central = QWidget(); central.setObjectName("page")
        outer = QHBoxLayout(central); outer.setContentsMargins(0, 0, 0, 0); outer.setSpacing(0)

        side = QFrame(); side.setObjectName("sidebar"); side.setFixedWidth(230)
        nav = QVBoxLayout(side); nav.setContentsMargins(16, 24, 16, 20); nav.setSpacing(6)
        brand = QHBoxLayout()
        logo = label(""); logo.setPixmap(pixmap("pastel", GOLD, 40))
        name = label("Pastelaria\nPDV"); name.setStyleSheet("font-size:19px;font-weight:900")
        brand.addWidget(logo); brand.addSpacing(6); brand.addWidget(name); brand.addStretch()
        nav.addLayout(brand); nav.addSpacing(28)

        self.stack = QStackedWidget()
        self.group = QButtonGroup(self)
        self.add_page(nav, "Ponto de venda", "cart", self.pos_page())
        self.add_page(nav, "Vendas", "receipt", self.sales_page())
        self.add_page(nav, "Caixa", "cash", self.cash_page())
        if user["role"] in (ROLE_ADMIN, ROLE_SUPERVISOR):
            self.add_page(nav, "Produtos", "box", self.products_page())
            self.add_page(nav, "Usuários", "users", self.users_page())
        nav.addStretch()

        self.clock = label(""); self.clock.setStyleSheet("font-size:13px;color:#CDB9E0")
        self.clock.setAlignment(Qt.AlignCenter)
        who = label(user["full_name"], wrap=True); who.setStyleSheet("font-weight:800;font-size:15px")
        color, soft = ROLES.get(user["role"], ROLES["VENDEDOR"])
        role = label(user["role"].title())
        role.setStyleSheet(f"background:{soft};color:{color};border-radius:10px;padding:3px 10px;font-weight:700;font-size:12px")
        logout = button("Sair da conta", "nav", "logout"); logout.clicked.connect(self.logout)
        nav.addWidget(who); nav.addWidget(role, alignment=Qt.AlignLeft)
        nav.addSpacing(8); nav.addWidget(logout); nav.addWidget(self.clock)

        outer.addWidget(side); outer.addWidget(self.stack, 1)
        self.setCentralWidget(central)
        timer = QTimer(self); timer.timeout.connect(self.tick); timer.start(1000); self.tick()

    def tick(self):
        self.clock.setText(QDateTime.currentDateTime().toString("dd/MM/yyyy  •  HH:mm"))

    def add_page(self, nav, text, icon_name, page):
        btn = button(text, "nav", icon_name); btn.setCheckable(True)
        self.group.addButton(btn)
        btn.clicked.connect(lambda: self.show_page(page))
        nav.addWidget(btn); self.stack.addWidget(page)
        if self.stack.count() == 1:
            btn.setChecked(True); self.stack.setCurrentWidget(page)

    def show_page(self, page):
        # Recarrega os dados para refletir cadastros feitos em outras telas.
        getattr(page, "reload", lambda: None)()
        self.stack.setCurrentWidget(page)

    def pos_page(self):
        from app.ui.pos import POSPage
        return POSPage(self.user)

    def sales_page(self):
        from app.ui.sales import SalesPage
        return SalesPage(self.user)

    def cash_page(self):
        from app.ui.cash import CashPage
        return CashPage(self.user)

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
