from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLineEdit,
    QFrame, QScrollArea, QButtonGroup, QMessageBox)
from app.services.product_service import list_products, list_categories
from app.services.sales_service import finalize_sale
from app.ui.cash_summary import show_summary
from app.ui.components import FormDialog, button, card, label, money, page_header, shadow
from app.ui.theme import MUTED, PLUM, RASPBERRY, TANGERINE, VIOLET, category_style, icon, pixmap

METHODS = [("Dinheiro", "cash"), ("PIX", "pix"), ("Cartão de débito", "card"), ("Cartão de crédito", "card")]

class ProductCard(QFrame):
    """Cartão clicável: um clique adiciona o produto ao pedido."""
    def __init__(self, product, on_add):
        super().__init__(); self.product, self.on_add = product, on_add
        color, soft, icon_name = category_style(product.category)
        self.setObjectName("product"); self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(186)
        self.setStyleSheet(f"QFrame#product{{background:white;border:2px solid {soft};border-radius:18px}}"
                           f"QFrame#product:hover{{border-color:{color}}}")
        layout = QVBoxLayout(self); layout.setContentsMargins(14, 14, 14, 14)
        art = label(""); art.setPixmap(pixmap(icon_name, color, 40)); art.setAlignment(Qt.AlignCenter)
        art.setFixedHeight(64); art.setStyleSheet(f"background:{soft};border-radius:12px")
        name = label(product.name, wrap=True); name.setStyleSheet("font-weight:700;font-size:15px")
        foot = QHBoxLayout()
        price = label(money(product.price_cents))
        price.setStyleSheet(f"font-size:19px;font-weight:900;color:{color}")
        add = button(kind="step", icon_name="plus"); add.setFixedSize(34, 34)
        add.setStyleSheet(f"background:{color}"); add.setToolTip("Adicionar ao pedido")
        add.clicked.connect(lambda: on_add(product.id))
        foot.addWidget(price); foot.addStretch(); foot.addWidget(add)
        layout.addWidget(art); layout.addWidget(name, 1); layout.addLayout(foot)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.rect().contains(event.position().toPoint()):
            self.on_add(self.product.id)

class PaymentDialog(FormDialog):
    def __init__(self, parent, total):
        super().__init__(parent, "Pagamento", "Escolha a forma de pagamento", "Confirmar venda")
        value = label(money(total)); value.setAlignment(Qt.AlignCenter)
        value.setStyleSheet(f"font-size:40px;font-weight:900;color:{TANGERINE};padding:6px")
        self.body.addWidget(value)
        grid = QGridLayout(); self.group = QButtonGroup(self)
        for i, (method, icon_name) in enumerate(METHODS):
            b = button(method, "chip"); b.setCheckable(True); b.setMinimumHeight(64)
            b.setIcon(icon(icon_name, VIOLET, 24))
            self.group.addButton(b, i); grid.addWidget(b, i // 2, i % 2)
        self.group.button(0).setChecked(True)
        self.body.addLayout(grid)

    def method(self):
        return METHODS[self.group.checkedId()][0]

class POSPage(QWidget):
    def __init__(self, actor):
        super().__init__(); self.actor = actor; self.cart = {}; self.products = []
        self.columns = 0
        root = QHBoxLayout(self); root.setContentsMargins(26, 22, 22, 22); root.setSpacing(20)

        left = QVBoxLayout(); left.setSpacing(14)
        header = page_header(left, "Ponto de venda", "Toque em um produto para adicionar ao pedido")
        summary = button("Caixa", "ghost", "cash", VIOLET); summary.setToolTip("Resumo do caixa")
        summary.clicked.connect(lambda: show_summary(self, self.actor))
        header.addWidget(summary)
        self.search = QLineEdit(); self.search.setPlaceholderText("Pesquisar produto...")
        self.search.addAction(icon("search", MUTED), QLineEdit.LeadingPosition)
        left.addWidget(self.search)
        self.categories = QButtonGroup(self); self.category_name = "Todas"
        self.chips = QScrollArea(); self.chips.setWidgetResizable(True); self.chips.setFixedHeight(58)
        self.chips.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        left.addWidget(self.chips)
        self.scroll = QScrollArea(); self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        left.addWidget(self.scroll, 1)
        root.addLayout(left, 1)

        panel = card(); panel.setFixedWidth(360); shadow(panel)
        side = QVBoxLayout(panel); side.setContentsMargins(18, 18, 18, 18); side.setSpacing(10)
        head = QHBoxLayout(); head.addWidget(label("Pedido atual", "title")); head.addStretch()
        self.count = label("", "muted"); head.addWidget(self.count); side.addLayout(head)
        self.items = QScrollArea(); self.items.setWidgetResizable(True)
        self.items.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        side.addWidget(self.items, 1)
        box = QFrame(); box.setObjectName("total")
        box.setStyleSheet(f"QFrame#total{{background:{PLUM};border-radius:14px}}QFrame#total QLabel{{color:white}}")
        row = QHBoxLayout(box); row.setContentsMargins(16, 14, 16, 14)
        row.addWidget(label("Total")); row.addStretch()
        self.total = label(""); self.total.setStyleSheet("font-size:28px;font-weight:900;color:#FFB400")
        row.addWidget(self.total); side.addWidget(box)
        self.status = label("", wrap=True); self.status.setAlignment(Qt.AlignCenter)
        self.status.setStyleSheet("color:#0E8C45;font-weight:700"); side.addWidget(self.status)
        self.finish_button = button("Finalizar venda", "success", "check")
        self.finish_button.clicked.connect(self.finish); side.addWidget(self.finish_button)
        root.addWidget(panel)

        self.search.textChanged.connect(self.load_catalog)
        self.categories.buttonClicked.connect(self.select_category)
        self.reload()

    def reload(self):
        self.draw_categories(); self.load_catalog(); self.refresh_order()

    def draw_categories(self):
        names = ["Todas", *list_categories(active_only=True)]
        if self.category_name not in names: self.category_name = "Todas"
        for b in self.categories.buttons(): self.categories.removeButton(b)
        holder = QWidget(); row = QHBoxLayout(holder); row.setContentsMargins(0, 0, 0, 0)
        for name in names:
            b = button(name.replace("&", "&&"), "chip"); b.setCheckable(True)
            b.setProperty("category", name); b.setStyleSheet("padding:10px 12px")
            if name != "Todas":
                color, _, icon_name = category_style(name); b.setIcon(icon(icon_name, color))
            b.setChecked(name == self.category_name)
            self.categories.addButton(b); row.addWidget(b)
        row.addStretch(); self.chips.setWidget(holder)

    def select_category(self, chip):
        self.category_name = chip.property("category"); self.load_catalog()

    def load_catalog(self, *_):
        self.products = list_products(self.category_name, self.search.text())
        self.draw_catalog()

    def column_count(self):
        return max(2, self.scroll.viewport().width() // 200)

    def draw_catalog(self):
        holder = QWidget(); grid = QGridLayout(holder)
        grid.setContentsMargins(0, 0, 8, 0); grid.setSpacing(14)
        self.columns = self.column_count()
        for i, product in enumerate(self.products):
            grid.addWidget(ProductCard(product, self.add_item), i // self.columns, i % self.columns)
        for c in range(self.columns): grid.setColumnStretch(c, 1)
        if not self.products:
            empty = label("Nenhum produto encontrado.", "muted"); empty.setAlignment(Qt.AlignCenter)
            grid.addWidget(empty, 0, 0, 1, self.columns)
        grid.setRowStretch(grid.rowCount(), 1)
        self.scroll.setWidget(holder)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.columns and self.column_count() != self.columns: self.draw_catalog()

    def showEvent(self, event):
        super().showEvent(event)
        if self.column_count() != self.columns: self.draw_catalog()

    def add_item(self, product_id):
        self.change_quantity(product_id, 1)

    def change_quantity(self, product_id, delta):
        quantity = self.cart.get(product_id, 0) + delta
        if quantity > 0: self.cart[product_id] = quantity
        else: self.cart.pop(product_id, None)
        self.status.clear(); self.refresh_order()

    def remove_item(self, product_id):
        self.cart.pop(product_id, None); self.refresh_order()

    def cart_total(self, products):
        return sum(products[pid].price_cents * q for pid, q in self.cart.items() if pid in products)

    def step(self, icon_name, color, tip, action):
        b = button(kind="step", icon_name=icon_name, color=color)
        b.setFixedSize(30, 30); b.setToolTip(tip); b.clicked.connect(action)
        return b

    def refresh_order(self):
        products = {p.id: p for p in list_products(active_only=False)}
        holder = QWidget(); column = QVBoxLayout(holder)
        column.setContentsMargins(0, 0, 4, 0); column.setSpacing(8)
        for pid, qty in self.cart.items():
            p = products.get(pid)
            if not p: continue
            item = QFrame(); item.setObjectName("item")
            item.setStyleSheet("QFrame#item{background:#FFF7F0;border-radius:12px}")
            box = QVBoxLayout(item); box.setContentsMargins(12, 10, 10, 10)
            top = QHBoxLayout()
            name = label(p.name, wrap=True); name.setStyleSheet("font-weight:700")
            sub = label(money(p.price_cents * qty)); sub.setStyleSheet("font-weight:800")
            top.addWidget(name, 1); top.addWidget(sub); box.addLayout(top)
            bottom = QHBoxLayout()
            bottom.addWidget(label(f"{money(p.price_cents)} cada", "muted")); bottom.addStretch()
            number = label(str(qty)); number.setFixedWidth(30); number.setAlignment(Qt.AlignCenter)
            number.setStyleSheet("font-weight:800;font-size:16px")
            bottom.addWidget(self.step("minus", VIOLET, "Diminuir", lambda _, i=pid: self.change_quantity(i, -1)))
            bottom.addWidget(number)
            bottom.addWidget(self.step("plus", VIOLET, "Aumentar", lambda _, i=pid: self.change_quantity(i, 1)))
            bottom.addWidget(self.step("trash", RASPBERRY, "Remover item", lambda _, i=pid: self.remove_item(i)))
            box.addLayout(bottom); column.addWidget(item)
        if not self.cart:
            empty = label("Seu pedido está vazio.\nEscolha um produto ao lado.", "muted")
            empty.setAlignment(Qt.AlignCenter); column.addStretch(); column.addWidget(empty)
        column.addStretch()
        self.items.setWidget(holder)
        units = sum(self.cart.values())
        self.count.setText(f"{units} {'item' if units == 1 else 'itens'}")
        self.total.setText(money(self.cart_total(products)))
        self.finish_button.setEnabled(bool(self.cart))

    def finish(self):
        if not self.cart:
            QMessageBox.warning(self, "Pedido vazio", "Adicione produtos antes de finalizar."); return
        total = self.cart_total({p.id: p for p in list_products(active_only=False)})
        dialog = PaymentDialog(self, total)
        if not dialog.exec(): return
        try:
            sale_id, amount = finalize_sale(self.actor, self.cart, [{"method": dialog.method(), "amount_cents": total}])
            self.cart.clear(); self.refresh_order()
            self.status.setText(f"Venda #{sale_id} concluída: {money(amount)}")
        except Exception as e:
            QMessageBox.warning(self, "Não foi possível finalizar", str(e))
