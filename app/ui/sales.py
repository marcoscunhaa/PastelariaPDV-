from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QTableWidgetItem, QMessageBox
from app.services.sales_service import list_sales, cancel_sale
from app.ui.authorization import AuthorizedDialog
from app.ui.components import badge, button, money, page_header, table

class SalesPage(QWidget):
    def __init__(self, actor):
        super().__init__(); self.actor = actor; self.rows = []
        layout = QVBoxLayout(self); layout.setContentsMargins(26, 22, 26, 22); layout.setSpacing(14)
        page_header(layout, "Vendas", "Histórico e cancelamentos")
        self.table = table(["Venda", "Data e hora", "Itens", "Vendedor", "Pagamento", "Total", "Status"], stretch=2)
        layout.addWidget(self.table, 1)
        actions = QHBoxLayout(); actions.addStretch()
        cancel = button("Cancelar venda", "danger", "trash", "#B4184B"); cancel.clicked.connect(self.cancel)
        actions.addWidget(cancel); layout.addLayout(actions)
        self.reload()

    def reload(self):
        self.rows = list_sales(self.actor)
        self.table.clearContents(); self.table.setRowCount(len(self.rows))
        for r, (sale, seller, reason) in enumerate(self.rows):
            items = ", ".join(f"{i.quantity}x {i.product_name}" for i in sale.items)
            values = [f"#{sale.id}", sale.created_at.strftime("%d/%m/%Y %H:%M"), items, seller,
                      ", ".join(p.method for p in sale.payments), money(sale.total_cents)]
            for c, v in enumerate(values):
                cell = QTableWidgetItem(v); cell.setToolTip(v); self.table.setItem(r, c, cell)
            cancelled = sale.status == "CANCELADA"
            style = ("Cancelada", "#B4184B", "#FDE3EC") if cancelled else ("Concluída", "#0E8C45", "#DCF5E6")
            tag = badge(*style)
            if cancelled: self.table.item(r, 2).setToolTip(f"{items}\nMotivo do cancelamento: {reason}")
            self.table.setCellWidget(r, 6, tag)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(6, header.ResizeMode.Fixed); self.table.setColumnWidth(6, 140)

    def cancel(self):
        row = self.table.currentRow()
        if not 0 <= row < len(self.rows):
            QMessageBox.information(self, "Cancelar venda", "Selecione uma venda na lista."); return
        sale = self.rows[row][0]
        if sale.status == "CANCELADA":
            QMessageBox.information(self, "Cancelar venda", "Esta venda já foi cancelada."); return
        dialog = AuthorizedDialog(self, f"Cancelar venda #{sale.id}",
                                  f"Valor: {money(sale.total_cents)}", "Autorizar cancelamento")
        reason = dialog.add_field("Motivo", QLineEdit())
        dialog.add_authorization()
        while dialog.exec():
            try:
                cancel_sale(self.actor, sale.id, reason.text(), *dialog.credentials())
                self.reload(); return
            except Exception as e:
                QMessageBox.warning(self, "Não foi possível cancelar", str(e)); dialog.password.clear()
