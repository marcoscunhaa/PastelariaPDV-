from PySide6.QtWidgets import QWidget, QVBoxLayout, QLineEdit, QTableWidgetItem, QMessageBox
from app.services.cash_service import SANGRIA, DEPOSITO, register_movement, list_movements
from app.ui.authorization import AuthorizedDialog
from app.ui.components import badge, button, money, money_field, page_header, table

class CashPage(QWidget):
    def __init__(self, actor):
        super().__init__(); self.actor = actor
        layout = QVBoxLayout(self); layout.setContentsMargins(26, 22, 26, 22); layout.setSpacing(14)
        header = page_header(layout, "Caixa", "Sangrias e depósitos")
        withdraw = button("Sangria", "danger", "minus", "#B4184B")
        withdraw.clicked.connect(lambda: self.register(SANGRIA))
        deposit = button("Depósito", icon_name="plus")
        deposit.clicked.connect(lambda: self.register(DEPOSITO))
        header.addWidget(withdraw); header.addWidget(deposit)
        self.table = table(["Data e hora", "Tipo", "Valor", "Motivo", "Responsável", "Autorizado por"], stretch=3)
        layout.addWidget(self.table, 1)
        self.reload()

    def reload(self):
        rows = list_movements(self.actor)
        self.table.clearContents(); self.table.setRowCount(len(rows))
        for r, (m, user, boss) in enumerate(rows):
            for c, v in [(0, m.created_at.strftime("%d/%m/%Y %H:%M")), (2, money(m.amount_cents)),
                         (3, m.reason), (4, user), (5, boss)]:
                self.table.setItem(r, c, QTableWidgetItem(v))
            style = ("Sangria", "#B4184B", "#FDE3EC") if m.kind == SANGRIA else ("Depósito", "#0E8C45", "#DCF5E6")
            self.table.setCellWidget(r, 1, badge(*style))
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(1, header.ResizeMode.Fixed); self.table.setColumnWidth(1, 130)

    def register(self, kind):
        title = "Sangria" if kind == SANGRIA else "Depósito"
        dialog = AuthorizedDialog(self, title,
            "Retirada de dinheiro do caixa" if kind == SANGRIA else "Reforço de dinheiro no caixa", "Autorizar")
        amount = dialog.add_field("Valor", money_field())
        reason = dialog.add_field("Motivo", QLineEdit())
        dialog.add_authorization()
        while dialog.exec():
            try:
                register_movement(self.actor, kind, round(amount.value() * 100), reason.text(), *dialog.credentials())
                self.reload(); return
            except Exception as e:
                QMessageBox.warning(self, "Não foi possível registrar", str(e)); dialog.password.clear()
