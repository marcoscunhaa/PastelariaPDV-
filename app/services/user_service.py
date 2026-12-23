from sqlalchemy import select
from app.database.connection import SessionLocal
from app.database.models import User
from app.auth.password import hash_password, verify_password
from app.auth.permissions import ROLE_ADMIN, ROLE_SUPERVISOR, ROLE_SELLER, require_role

def ensure_initial_admin():
    with SessionLocal() as db:
        if db.scalar(select(User).where(User.username == "admin")) is None:
            db.add(User(full_name="Administrador", username="admin",
                        password_hash=hash_password("admin123"), role=ROLE_ADMIN))
            db.commit()

def list_users():
    with SessionLocal() as db:
        return db.scalars(select(User).order_by(User.full_name)).all()

def authenticate(username, password):
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.username == username, User.active.is_(True)))
        if user and verify_password(user.password_hash, password):
            return {"id": user.id, "full_name": user.full_name, "username": user.username, "role": user.role}
    return None

def create_user(actor, full_name, username, password, role):
    require_role(actor, ROLE_ADMIN, ROLE_SUPERVISOR)
    if actor["role"] == ROLE_SUPERVISOR and role != ROLE_SELLER:
        raise PermissionError("Supervisores só podem criar vendedores.")
    if not full_name.strip() or not username.strip() or len(password) < 8:
        raise ValueError("Informe nome, usuário e senha com pelo menos 8 caracteres.")
    with SessionLocal.begin() as db:
        if db.scalar(select(User).where(User.username == username.strip())):
            raise ValueError("Este nome de usuário já está cadastrado.")
        db.add(User(full_name=full_name.strip(), username=username.strip(),
                    password_hash=hash_password(password), role=role, created_by=actor["id"]))

def change_password(actor, user_id, new_password):
    require_role(actor, ROLE_ADMIN, ROLE_SUPERVISOR)
    if len(new_password) < 8:
        raise ValueError("A senha deve ter pelo menos 8 caracteres.")
    with SessionLocal.begin() as db:
        target = db.get(User, user_id)
        if not target:
            raise ValueError("Usuário não encontrado.")
        if actor["role"] == ROLE_SUPERVISOR and target.role != ROLE_SELLER:
            raise PermissionError("Supervisores só podem alterar vendedores.")
        target.password_hash = hash_password(new_password)
