from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QComboBox,
    QCompleter, QTableWidgetItem, QMessageBox)
from app.services.product_service import (list_products, list_categories, save_product,
    deactivate_product)
from app.ui.components import FormDialog, badge, button, money, money_field, page_header, table
from app.ui.theme import MUTED, VIOLET, category_style, icon

class ProductDialog(FormDialog):
    def __init__(self, parent, product=None):
        super().__init__(parent, "Editar produto" if product else "Novo produto",
                         "Ao salvar, o produto fica disponível para venda.")
        self.name = self.add_field("Nome", QLineEdit(product.name if product else ""))
        self.category = self.add_field("Categoria", QLineEdit())
        self.category.setPlaceholderText("Ex.: Pastéis, Combos, Porções"); self.category.setMaxLength(40)
        completer = QCompleter(list_categories(), self.category)
        completer.setCaseSensitivity(Qt.CaseInsensitive); self.category.setCompleter(completer)
        self.price = self.add_field("Preço de venda", money_field())
        self.description = self.add_field("Descrição (opcional)", QLineEdit())
        self.code = self.add_field("Código (opcional)", QLineEdit())
        if product:
            self.category.setText(product.category)
            self.price.setValue(product.price_cents / 100)
            self.description.setText(product.description or "")
            self.code.setText(product.code or "")

class ProductsPage(QWidget):
    def __init__(self, actor):
        super().__init__(); self.actor = actor; self.items = []
        layout = QVBoxLayout(self); layout.setContentsMargins(26, 22, 26, 22); layout.setSpacing(14)
        header = page_header(layout, "Produtos", "Cardápio, preços e disponibilidade")
        add = button("Novo produto", icon_name="plus"); add.clicked.connect(self.add_product)
        header.addWidget(add)
        row = QHBoxLayout(); self.search = QLineEdit(); self.search.setPlaceholderText("Buscar produto...")
        self.search.addAction(icon("search", MUTED), QLineEdit.LeadingPosition)
        self.category = QComboBox(); self.category.setMinimumWidth(180)
        row.addWidget(self.search, 1); row.addWidget(self.category); layout.addLayout(row)
        self.table = table(["ID", "Produto", "Categoria", "Preço", "Status"], stretch=1)
        layout.addWidget(self.table, 1)
        actions = QHBoxLayout(); actions.addStretch()
        off = button("Desativar", "danger", "trash", "#B4184B"); off.clicked.connect(self.disable_product)
        edit = button("Editar / reativar", "ghost", "edit", VIOLET); edit.clicked.connect(self.edit_product)
        actions.addWidget(off); actions.addWidget(edit); layout.addLayout(actions)
        self.search.textChanged.connect(self.load); self.category.currentTextChanged.connect(self.load)
        self.table.doubleClicked.connect(self.edit_product)
        self.refresh_categories(); self.load()

    def reload(self):
        self.refresh_categories(); self.load()

    def refresh_categories(self):
        current = self.category.currentText()
        self.category.blockSignals(True); self.category.clear()
        self.category.addItems(["Todas", *list_categories()])
        self.category.setCurrentText(current or "Todas")
        self.category.blockSignals(False)

    def load(self, *_):
        self.items = list_products(self.category.currentText(), self.search.text(), active_only=False)
        self.table.clearContents(); self.table.setRowCount(len(self.items))
        for r, p in enumerate(self.items):
            for c, v in [(0, p.id), (1, p.name), (3, money(p.price_cents))]:
                self.table.setItem(r, c, QTableWidgetItem(str(v)))
            color, soft, _ = category_style(p.category)
            self.table.setCellWidget(r, 2, badge(p.category, color, soft))
            status = ("Disponível", "#0E8C45", "#DCF5E6") if p.active else ("Indisponível", "#B4184B", "#FDE3EC")
            self.table.setCellWidget(r, 4, badge(*status))
        self.table.resizeColumnsToContents()
        self.table.setColumnWidth(2, 220); self.table.setColumnWidth(4, 160)
        for c in (2, 4): self.table.horizontalHeader().setSectionResizeMode(c, self.table.horizontalHeader().ResizeMode.Fixed)

    def selected(self):
        row = self.table.currentRow()
        return self.items[row] if 0 <= row < len(self.items) else None

    def add_product(self): self.edit_dialog()

    def edit_product(self, *_):
        product = self.selected()
        if product: self.edit_dialog(product)
        else: QMessageBox.information(self, "Editar", "Selecione um produto na lista.")

    def edit_dialog(self, product=None):
        dialog = ProductDialog(self, product)
        while dialog.exec():
            try:
                save_product(self.actor, dialog.name.text(), dialog.category.text(),
                             round(dialog.price.value() * 100), dialog.description.text().strip(),
                             dialog.code.text().strip() or None, product.id if product else None)
                self.reload(); return
            except Exception as e:
                QMessageBox.warning(self, "Não foi possível salvar", str(e))

    def disable_product(self):
        product = self.selected()
        if not product:
            QMessageBox.information(self, "Desativar", "Selecione um produto na lista."); return
        if QMessageBox.question(self, "Desativar produto", f"Desativar “{product.name}”?") != QMessageBox.Yes: return
        try: deactivate_product(self.actor, product.id); self.load()
        except Exception as e: QMessageBox.warning(self, "Erro", str(e))
