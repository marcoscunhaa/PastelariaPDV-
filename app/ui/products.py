from PySide6.QtWidgets import (QWidget,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QTableWidget,
    QTableWidgetItem,QLineEdit,QComboBox,QInputDialog,QMessageBox)
from app.services.product_service import list_products, save_product, deactivate_product

def money(cents): return f"R$ {cents/100:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

class ProductsPage(QWidget):
    def __init__(self, actor):
        super().__init__(); self.actor=actor
        layout=QVBoxLayout(self)
        title=QLabel("Produtos"); title.setObjectName("heading"); layout.addWidget(title)
        row=QHBoxLayout(); self.search=QLineEdit(); self.search.setPlaceholderText("Buscar produto...")
        self.category=QComboBox(); self.category.addItems(["Todas","Pastéis","Bebidas","Doces"])
        add=QPushButton("Novo produto"); add.clicked.connect(self.add_product)
        refresh=QPushButton("Atualizar"); refresh.clicked.connect(self.load)
        row.addWidget(self.search); row.addWidget(self.category); row.addWidget(add); row.addWidget(refresh); layout.addLayout(row)
        self.search.textChanged.connect(self.load); self.category.currentTextChanged.connect(self.load)
        self.table=QTableWidget(0,5); self.table.setHorizontalHeaderLabels(["ID","Produto","Categoria","Preço","Status"])
        layout.addWidget(self.table)
        actions=QHBoxLayout(); edit=QPushButton("Editar selecionado"); edit.clicked.connect(self.edit_product)
        off=QPushButton("Desativar"); off.clicked.connect(self.disable_product)
        actions.addWidget(edit); actions.addWidget(off); layout.addLayout(actions); self.load()
    def load(self):
        items=list_products(self.category.currentText(),self.search.text())
        self.table.setRowCount(len(items))
        for r,p in enumerate(items):
            for c,v in enumerate([p.id,p.name,p.category,money(p.price_cents),"Disponível" if p.active else "Indisponível"]):
                self.table.setItem(r,c,QTableWidgetItem(str(v)))
    def selected(self):
        row=self.table.currentRow()
        return int(self.table.item(row,0).text()) if row>=0 else None
    def add_product(self): self.edit_dialog()
    def edit_product(self):
        pid=self.selected()
        if pid: self.edit_dialog(pid)
    def edit_dialog(self,pid=None):
        from app.database.connection import SessionLocal
        from app.database.models import Product
        p=None
        if pid:
            with SessionLocal() as db:
                obj=db.get(Product,pid)
                if obj: p=(obj.name,obj.category,obj.price_cents,obj.description or "",obj.code or "")
        name,ok=QInputDialog.getText(self,"Produto","Nome:",text=p[0] if p else "")
        if not ok:return
        cat,ok=QInputDialog.getItem(self,"Categoria","Categoria:",["Pastéis","Bebidas","Doces"],["Pastéis","Bebidas","Doces"].index(p[1]) if p else 0,False)
        if not ok:return
        price,ok=QInputDialog.getText(self,"Preço","Preço em reais (ex.: 12,50):",text=(f"{p[2]/100:.2f}".replace(".",",") if p else ""))
        if not ok:return
        try:
            cents=round(float(price.replace(".","").replace(",","."))*100)
            save_product(self.actor,name,cat,cents,p[3] if p else "",p[4] if p else None,pid)
            self.load()
        except Exception as e: QMessageBox.warning(self,"Não foi possível salvar",str(e))
    def disable_product(self):
        pid=self.selected()
        if not pid:return
        try: deactivate_product(self.actor,pid); self.load()
        except Exception as e: QMessageBox.warning(self,"Erro",str(e))
