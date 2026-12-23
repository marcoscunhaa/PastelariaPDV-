from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QComboBox,
    QTableWidgetItem, QMessageBox)
from app.services.user_service import list_users, create_user, change_password
from app.auth.permissions import ROLE_ADMIN, ROLE_SUPERVISOR, ROLE_SELLER
from app.ui.components import FormDialog, badge, button, page_header, table
from app.ui.theme import ROLES, VIOLET

def password_field():
    field = QLineEdit(); field.setEchoMode(QLineEdit.Password)
    field.setPlaceholderText("Mínimo de 8 caracteres")
    return field

class UsersPage(QWidget):
    def __init__(self, actor):
        super().__init__(); self.actor = actor; self.users = []
        layout = QVBoxLayout(self); layout.setContentsMargins(26, 22, 26, 22); layout.setSpacing(14)
        header = page_header(layout, "Usuários", "Equipe e níveis de acesso")
        add = button("Novo usuário", icon_name="plus"); add.clicked.connect(self.add_user)
        header.addWidget(add)
        self.table = table(["ID", "Nome", "Login", "Perfil", "Status"], stretch=1)
        layout.addWidget(self.table, 1)
        actions = QHBoxLayout(); actions.addStretch()
        reset = button("Redefinir senha", "ghost", "lock", VIOLET); reset.clicked.connect(self.reset_password)
        actions.addWidget(reset); layout.addLayout(actions)
        self.load()

    reload = property(lambda self: self.load)

    def load(self):
        self.users = list_users(); self.table.clearContents(); self.table.setRowCount(len(self.users))
        for r, u in enumerate(self.users):
            for c, v in enumerate([u.id, u.full_name, u.username]):
                self.table.setItem(r, c, QTableWidgetItem(str(v)))
            self.table.setCellWidget(r, 3, badge(u.role.title(), *ROLES.get(u.role, ROLES[ROLE_SELLER])))
            status = ("Ativo", "#0E8C45", "#DCF5E6") if u.active else ("Inativo", "#B4184B", "#FDE3EC")
            self.table.setCellWidget(r, 4, badge(*status))
        header = self.table.horizontalHeader()
        for c, width in ((3, 190), (4, 130)):
            header.setSectionResizeMode(c, header.ResizeMode.Fixed); self.table.setColumnWidth(c, width)

    def add_user(self):
        dialog = FormDialog(self, "Novo usuário", "Cadastre um membro da equipe")
        name = dialog.add_field("Nome completo", QLineEdit())
        username = dialog.add_field("Nome de usuário (login)", QLineEdit())
        password = dialog.add_field("Senha", password_field())
        confirm = dialog.add_field("Confirmar senha", password_field())
        role = dialog.add_field("Perfil de acesso", QComboBox())
        role.addItems([ROLE_SELLER] if self.actor["role"] == ROLE_SUPERVISOR
                      else [ROLE_SELLER, ROLE_SUPERVISOR, ROLE_ADMIN])
        while dialog.exec():
            try:
                if password.text() != confirm.text(): raise ValueError("As senhas não conferem.")
                create_user(self.actor, name.text(), username.text(), password.text(), role.currentText())
                self.load(); return
            except Exception as e: QMessageBox.warning(self, "Não foi possível salvar", str(e))

    def reset_password(self):
        row = self.table.currentRow()
        if not 0 <= row < len(self.users):
            QMessageBox.information(self, "Redefinir senha", "Selecione um usuário na lista."); return
        user = self.users[row]
        dialog = FormDialog(self, "Redefinir senha", f"Usuário: {user.full_name}")
        password = dialog.add_field("Nova senha", password_field())
        confirm = dialog.add_field("Confirmar nova senha", password_field())
        while dialog.exec():
            try:
                if password.text() != confirm.text(): raise ValueError("As senhas não conferem.")
                change_password(self.actor, user.id, password.text())
                QMessageBox.information(self, "Sucesso", "Senha atualizada."); return
            except Exception as e: QMessageBox.warning(self, "Erro", str(e))
