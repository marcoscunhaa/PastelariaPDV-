from PySide6.QtWidgets import QWidget,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QTableWidget,QTableWidgetItem,QInputDialog,QMessageBox
from app.services.user_service import list_users,create_user,change_password
from app.auth.permissions import ROLE_ADMIN,ROLE_SUPERVISOR,ROLE_SELLER

class UsersPage(QWidget):
    def __init__(self,actor):
        super().__init__(); self.actor=actor
        layout=QVBoxLayout(self); title=QLabel("Usuários"); title.setObjectName("heading"); layout.addWidget(title)
        row=QHBoxLayout(); add=QPushButton("Novo usuário"); add.clicked.connect(self.add_user)
        reset=QPushButton("Redefinir senha"); reset.clicked.connect(self.reset_password)
        row.addWidget(add); row.addWidget(reset); layout.addLayout(row)
        self.table=QTableWidget(0,4); self.table.setHorizontalHeaderLabels(["ID","Nome","Login","Perfil"]); layout.addWidget(self.table); self.load()
    def load(self):
        users=list_users(); self.table.setRowCount(len(users))
        for r,u in enumerate(users):
            for c,v in enumerate([u.id,u.full_name,u.username,u.role]): self.table.setItem(r,c,QTableWidgetItem(str(v)))
    def add_user(self):
        name,ok=QInputDialog.getText(self,"Novo usuário","Nome completo:")
        if not ok:return
        username,ok=QInputDialog.getText(self,"Novo usuário","Nome de usuário:")
        if not ok:return
        password,ok=QInputDialog.getText(self,"Novo usuário","Senha (mínimo 8 caracteres):")
        if not ok:return
        roles=["VENDEDOR"] if self.actor["role"]==ROLE_SUPERVISOR else ["VENDEDOR","SUPERVISOR","ADMINISTRADOR"]
        role,ok=QInputDialog.getItem(self,"Perfil","Perfil de acesso:",roles,0,False)
        if not ok:return
        try: create_user(self.actor,name,username,password,role); self.load()
        except Exception as e: QMessageBox.warning(self,"Erro",str(e))
    def reset_password(self):
        row=self.table.currentRow()
        if row<0:return
        uid=int(self.table.item(row,0).text())
        password,ok=QInputDialog.getText(self,"Redefinir senha","Nova senha:")
        if not ok:return
        try: change_password(self.actor,uid,password); QMessageBox.information(self,"Sucesso","Senha atualizada.")
        except Exception as e: QMessageBox.warning(self,"Erro",str(e))
