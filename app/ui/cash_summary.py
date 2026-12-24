"""Painel de valores do caixa, usado na tela Caixa e no Ponto de venda."""
from PySide6.QtCore import QDate, QLocale, Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QFrame, QScrollArea
from app.config import DAY_START_HOUR
from app.utils_day import business_date
from app.services.cash_service import cash_summary
from app.ui.components import FormDialog, button, label, money, shadow
from app.ui.theme import GOLD, GREEN, PLUM, RASPBERRY, TANGERINE, TEAL, VIOLET, pixmap

def _text(text, style):
    w = label(text); w.setStyleSheet(style)
    return w

class CashSummary(QWidget):
    def __init__(self, data):
        super().__init__()
        root = QVBoxLayout(self); root.setContentsMargins(0, 0, 0, 0); root.setSpacing(14)

        hero = QFrame(); hero.setObjectName("hero")
        hero.setStyleSheet("QFrame#hero{border-radius:20px;background:qlineargradient(x1:0,y1:0,x2:1,y2:1,"
                           f"stop:0 {PLUM}, stop:1 #6B1F73)}}")
        row = QHBoxLayout(hero); row.setContentsMargins(24, 18, 24, 18); row.setSpacing(28)
        main = QVBoxLayout(); main.setSpacing(2)
        main.addWidget(_text("DINHEIRO NO CAIXA HOJE", "color:#D9C6EC;font-size:12px;font-weight:800;letter-spacing:1px"))
        main.addWidget(_text(money(data["saldo"]), f"color:{GOLD};font-size:38px;font-weight:900"))
        row.addLayout(main); row.addStretch()
        parts = [("Vendas em dinheiro", money(data["dinheiro"])),
                 ("Depósitos", "+ " + money(data["depositos"])),
                 ("Sangrias", "− " + money(data["sangrias"]))]
        if data["estornos"]: parts.append(("Estornos anteriores", "− " + money(data["estornos"])))
        for title, value in parts:
            column = QVBoxLayout(); column.setSpacing(2); column.addStretch()
            column.addWidget(_text(title, "color:#D9C6EC;font-size:12px"))
            column.addWidget(_text(value, "color:white;font-size:16px;font-weight:800"))
            column.addStretch(); row.addLayout(column)
        root.addWidget(hero)

        day = QLocale(QLocale.Portuguese, QLocale.Brazil).toString(QDate(business_date()), "d 'de' MMMM")
        root.addWidget(label(f"Vendas de hoje, {day}", "title"))
        root.addWidget(label(f"O dia do caixa vira às {DAY_START_HOUR}h da manhã.", "muted"))
        cards = QHBoxLayout(); cards.setSpacing(12); cards.setContentsMargins(0, 0, 0, 10)
        for title, icon_name, color, value, detail in (
                ("Dinheiro", "cash", GREEN, data["dinheiro"], "recebido hoje"),
                ("PIX", "pix", TEAL, data["pix"], "recebido hoje"),
                ("Cartão", "card", VIOLET, data["debito"] + data["credito"],
                 f"Débito {money(data['debito'])}\nCrédito {money(data['credito'])}"),
                ("Total vendido", "receipt", TANGERINE, data["total"], "todas as formas")):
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
        root.addWidget(self.cancellations(data["cancelamentos"]))

    def cancellations(self, items):
        box = QFrame(); box.setObjectName("cancel")
        box.setStyleSheet("QFrame#cancel{background:white;border-radius:16px;border:1px solid #F0E2D8;"
                          f"border-left:4px solid {RASPBERRY}}}")
        column = QVBoxLayout(box); column.setContentsMargins(16, 12, 16, 12)
        head = QHBoxLayout(); art = label(""); art.setPixmap(pixmap("trash", RASPBERRY, 20))
        head.addWidget(art); head.addWidget(_text("Cancelamentos de hoje", "font-weight:700")); head.addStretch()
        count = len(items)
        summary = (f"{count} {'venda' if count == 1 else 'vendas'}  •  {money(sum(i['valor'] for i in items))}"
                   if count else "Nenhum cancelamento")
        head.addWidget(_text(summary, f"color:{RASPBERRY};font-weight:900;font-size:16px"))
        column.addLayout(head)
        if items:
            holder = QWidget(); rows = QVBoxLayout(holder); rows.setContentsMargins(0, 0, 8, 0)
            for item in items:
                line = QHBoxLayout()
                line.addWidget(_text(f"#{item['venda']}  •  {item['hora']:%H:%M}", "font-weight:700"))
                line.addWidget(label(item["motivo"], "muted", True), 1)
                line.addWidget(_text(money(item["valor"]), "font-weight:800"))
                rows.addLayout(line)
            scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setWidget(holder)
            scroll.setFixedHeight(min(count, 3) * 30 + 8)
            column.addWidget(scroll)
        return box

class SummaryDialog(FormDialog):
    def __init__(self, parent, data):
        super().__init__(parent, "Resumo do caixa", confirm="Fechar")
        self.setMinimumWidth(820)
        self.body.addWidget(CashSummary(data))
        # Janela apenas de consulta: esconde o botão Cancelar.
        for b in self.findChildren(type(self.ok)):
            if b is not self.ok: b.hide()

def show_summary(parent, actor):
    SummaryDialog(parent, cash_summary(actor)).exec()
