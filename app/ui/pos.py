from PySide6.QtWidgets import (QWidget,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QLineEdit,
    QComboBox,QTableWidget,QTableWidgetItem,QSpinBox,QMessageBox,QInputDialog)
from app.services.product_service import list_products
from app.services.sales_service import finalize_sale
from app.ui.products import money

class POSPage(QWidget):
    def __init__(self,actor):
        super().__init__(); self.actor=actor; self.cart={}
        root=QVBoxLayout(self); title=QLabel("Ponto de venda"); title.setObjectName("heading"); root.addWidget(title)
        controls=QHBoxLayout(); self.search=QLineEdit(); self.search.setPlaceholderText("Pesquisar produto...")
        self.category=QComboBox(); self.category.addItems(["Todas","Pastéis","Bebidas","Doces"])
        controls.addWidget(self.search); controls.addWidget(self.category); root.addLayout(controls)
        split=QHBoxLayout()
        left=QVBoxLayout(); self.catalog=QTableWidget(0,3); self.catalog.setHorizontalHeaderLabels(["Produto","Categoria","Preço"])
        left.addWidget(self.catalog); add=QPushButton("Adicionar selecionado"); add.clicked.connect(self.add_item); left.addWidget(add)
        right=QVBoxLayout(); right.addWidget(QLabel("Pedido atual"))
        self.order=QTableWidget(0,4); self.order.setHorizontalHeaderLabels(["Produto","Qtd.","Unitário","Subtotal"]); right.addWidget(self.order)
        remove=QPushButton("Remover item"); remove.clicked.connect(self.remove_item); right.addWidget(remove)
        self.total=QLabel("Total: R$ 0,00"); self.total.setStyleSheet("font-size:22px;font-weight:800;color:#172B46")
        finish=QPushButton("Finalizar venda"); finish.clicked.connect(self.finish)
        right.addWidget(self.total); right.addWidget(finish)
        split.addLayout(left,3); split.addLayout(right,2); root.addLayout(split)
        self.search.textChanged.connect(self.load_catalog); self.category.currentTextChanged.connect(self.load_catalog)
        self.load_catalog(); self.refresh_order()
    def load_catalog(self):
        self.products=list_products(self.category.currentText(),self.search.text())
        self.catalog.setRowCount(len(self.products))
        for r,p in enumerate(self.products):
            for c,v in enumerate([p.name,p.category,money(p.price_cents)]): self.catalog.setItem(r,c,QTableWidgetItem(str(v)))
    def add_item(self):
        r=self.catalog.currentRow()
        if r<0:return
        p=self.products[r]; self.cart[p.id]=self.cart.get(p.id,0)+1; self.refresh_order()
    def refresh_order(self):
        products={p.id:p for p in list_products(active_only=False)}
        self.order.setRowCount(len(self.cart)); total=0
        for r,(pid,qty) in enumerate(self.cart.items()):
            p=products.get(pid)
            if not p:continue
            sub=p.price_cents*qty; total+=sub
            for c,v in enumerate([p.name,qty,money(p.price_cents),money(sub)]): self.order.setItem(r,c,QTableWidgetItem(str(v)))
        self.total.setText(f"Total: {money(total)}")
    def remove_item(self):
        r=self.order.currentRow()
        if r<0:return
        pid=list(self.cart.keys())[r]; del self.cart[pid]; self.refresh_order()
    def finish(self):
        if not self.cart:
            QMessageBox.warning(self,"Pedido vazio","Adicione produtos antes de finalizar."); return
        total=sum(p.price_cents*q for p in list_products(active_only=False) for pid,q in self.cart.items() if p.id==pid)
        methods=["Dinheiro","PIX","Cartão de débito","Cartão de crédito"]
        method,ok=QInputDialog.getItem(self,"Pagamento","Forma de pagamento:",methods,0,False)
        if not ok:return
        try:
            sale_id,amount=finalize_sale(self.actor,self.cart,[{"method":method,"amount_cents":total}])
            QMessageBox.information(self,"Venda concluída",f"Venda #{sale_id} registrada com sucesso.\nTotal: {money(amount)}")
            self.cart.clear(); self.refresh_order()
        except Exception as e: QMessageBox.warning(self,"Não foi possível finalizar",str(e))
