"""Painel de valores do caixa, usado na tela Caixa e no Ponto de venda."""
from PySide6.QtCore import QDate, QLocale, Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLineEdit, QMessageBox
from app.auth.permissions import ROLE_SELLER
from app.services.cash_service import cash_summary
from app.ui.authorization import AuthorizedDialog
from app.ui.components import FormDialog, button, label, money, shadow
from app.ui.theme import GOLD, GREEN, PLUM, RASPBERRY, TANGERINE, TEAL, VIOLET, pixmap

def _text(text, style):
    w = label(text); w.setStyleSheet(style)
    return w

class CashSummary(QWidget):
    def __init__(self, data):
        super().__init__()
        today, everything = data["hoje"], data["acumulado"]
        root = QVBoxLayout(self); root.setContentsMargins(0, 0, 0, 0); root.setSpacing(14)

        hero = QFrame(); hero.setObjectName("hero")
        hero.setStyleSheet("QFrame#hero{border-radius:20px;background:qlineargradient(x1:0,y1:0,x2:1,y2:1,"
                           f"stop:0 {PLUM}, stop:1 #6B1F73)}}")
        row = QHBoxLayout(hero); row.setContentsMargins(24, 18, 24, 18); row.setSpacing(28)
        main = QVBoxLayout(); main.setSpacing(2)
        main.addWidget(_text("DINHEIRO NO CAIXA AGORA", "color:#D9C6EC;font-size:12px;font-weight:800;letter-spacing:1px"))
        main.addWidget(_text(money(data["saldo"]), f"color:{GOLD};font-size:38px;font-weight:900"))
        row.addLayout(main); row.addStretch()
        for title, value in (("Vendas em dinheiro", money(everything["dinheiro"])),
                             ("Depósitos", "+ " + money(everything["depositos"])),
                             ("Sangrias", "− " + money(everything["sangrias"]))):
            column = QVBoxLayout(); column.setSpacing(2); column.addStretch()
            column.addWidget(_text(title, "color:#D9C6EC;font-size:12px"))
            column.addWidget(_text(value, "color:white;font-size:16px;font-weight:800"))
            column.addStretch(); row.addLayout(column)
        root.addWidget(hero)

        day = QLocale(QLocale.Portuguese, QLocale.Brazil).toString(QDate.currentDate(), "d 'de' MMMM")
        root.addWidget(label(f"Vendas de hoje, {day}", "title"))
        cards = QHBoxLayout(); cards.setSpacing(12); cards.setContentsMargins(0, 0, 0, 10)
        for title, icon_name, color, value, detail in (
                ("Dinheiro", "cash", GREEN, today["dinheiro"], "recebido hoje"),
                ("PIX", "pix", TEAL, today["pix"], "recebido hoje"),
                ("Cartão", "card", VIOLET, today["debito"] + today["credito"],
                 f"Débito {money(today['debito'])}\nCrédito {money(today['credito'])}"),
                ("Total vendido", "receipt", TANGERINE, today["total"], "todas as formas")):
            box = QFrame(); box.setObjectName("metric")
            box.setStyleSheet(f"QFrame#metric{{background:white;border-radius:16px;border:1px solid #F0E2D8;"
                              f"border-top:4px solid {color}}}")
            column = QVBoxLayout(box); column.setContentsMargins(16, 14, 16, 14); column.setSpacing(4)
            head = QHBoxLayout(); art = label(""); art.setPixmap(pixmap(icon_name, color, 20))
            head.addWidget(art); head.addWidget(_text(title, "font-weight:700")); head.addStretch()
            column.addLayout(head)
            column.addWidget(_text(money(value), f"color:{color};font-size:22px;font-weight:900"))
            column.addWidget(_text(detail, "color:#776988;font-size:12px")); column.addStretch()
            box.setMinimumWidth(165); shadow(box, 18, 18); cards.addWidget(box, 1)
        root.addLayout(cards)

def load_summary(parent, actor):
    """Busca os valores; para vendedores, pede antes a autorização. Devolve None se cancelado."""
    if actor["role"] != ROLE_SELLER:
        return cash_summary(actor)
    dialog = AuthorizedDialog(parent, "Resumo do caixa", "Peça a um supervisor ou administrador", "Autorizar")
    dialog.add_authorization()
    while dialog.exec():
        try: return cash_summary(actor, *dialog.credentials())
        except Exception as e:
            QMessageBox.warning(parent, "Não autorizado", str(e)); dialog.password.clear()
    return None

class SummaryDialog(FormDialog):
    def __init__(self, parent, data):
        super().__init__(parent, "Resumo do caixa", confirm="Fechar")
        self.setMinimumWidth(820)
        self.body.addWidget(CashSummary(data))
        # Janela apenas de consulta: esconde o botão Cancelar.
        for b in self.findChildren(type(self.ok)):
            if b is not self.ok: b.hide()

def show_summary(parent, actor):
    data = load_summary(parent, actor)
    if data: SummaryDialog(parent, data).exec()
