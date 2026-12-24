from PySide6.QtCore import QDate, QLocale, QTimer
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QTableWidgetItem,
    QMessageBox, QButtonGroup, QDateEdit)
from app.utils_day import business_date
from app.services.sales_service import list_sales, cancel_sale
from app.ui.authorization import AuthorizedDialog
from app.ui.components import badge, button, label, money, page_header, table

class SalesPage(QWidget):
    def __init__(self, actor):
        super().__init__(); self.actor = actor; self.rows = []
        layout = QVBoxLayout(self); layout.setContentsMargins(26, 22, 26, 22); layout.setSpacing(14)
        page_header(layout, "Vendas", "Vendas do dia e cancelamentos")
        filters = QHBoxLayout()
        self.today_chip = button("Hoje", "chip"); self.today_chip.setCheckable(True)
        self.past_chip = button("Dias anteriores", "chip"); self.past_chip.setCheckable(True)
        self.modes = QButtonGroup(self)
        for chip in (self.today_chip, self.past_chip):
            self.modes.addButton(chip); filters.addWidget(chip)
        self.period = QWidget(); fields = QHBoxLayout(self.period); fields.setContentsMargins(12, 0, 0, 0)
        self.start, self.end = QDateEdit(), QDateEdit()
        for text, field in (("De", self.start), ("Até", self.end)):
            field.setDisplayFormat("dd/MM/yyyy"); field.setCalendarPopup(True); field.setMinimumWidth(140)
            field.setLocale(QLocale(QLocale.Portuguese, QLocale.Brazil))
            field.calendarWidget().setLocale(field.locale())
            fields.addWidget(label(text, "field")); fields.addWidget(field)
        search = button("Buscar", icon_name="search"); search.clicked.connect(self.load)
        fields.addWidget(search)
        filters.addWidget(self.period); filters.addStretch()
        self.summary = label("", "muted"); filters.addWidget(self.summary)
        layout.addLayout(filters)
        self.today_chip.clicked.connect(self.reload)
        self.past_chip.clicked.connect(self.show_past)
        self.table = table(["Venda", "Data e hora", "Itens", "Vendedor", "Pagamento", "Total", "Status"], stretch=2)
        layout.addWidget(self.table, 1)
        actions = QHBoxLayout(); actions.addStretch()
        cancel = button("Cancelar venda", "danger", "trash", "#B4184B"); cancel.clicked.connect(self.cancel)
        actions.addWidget(cancel); layout.addLayout(actions)
        self.reload()
        # Atualiza a lista na virada do expediente, mesmo com a tela aberta.
        timer = QTimer(self); timer.timeout.connect(self.check_new_day); timer.start(15000)

    def check_new_day(self):
        if business_date() != self.day: self.reload()

    def reload(self):
        """Volta ao dia atual; usado ao abrir a tela."""
        self.today_chip.setChecked(True); self.period.hide()
        self.load()

    def show_past(self):
        if not self.period.isHidden(): return
        yesterday = QDate(business_date()).addDays(-1)
        for field in (self.start, self.end):
            field.setMaximumDate(yesterday); field.setDate(yesterday)
        self.period.show(); self.load()

    def load(self):
        self.day = business_date()
        if self.past_chip.isChecked():
            self.rows = list_sales(self.actor, self.start.date().toPython(), self.end.date().toPython())
        else:
            self.rows = list_sales(self.actor)
        count = len(self.rows)
        if count: self.summary.setText(f"{count} {'venda' if count == 1 else 'vendas'}")
        else: self.summary.setText("Nenhuma venda no período" if self.past_chip.isChecked() else "Nenhuma venda hoje")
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
                self.load(); return
            except Exception as e:
                QMessageBox.warning(self, "Não foi possível cancelar", str(e)); dialog.password.clear()
