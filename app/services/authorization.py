from sqlalchemy import select
from app.database.models import User
from app.auth.password import verify_password
from app.auth.permissions import ROLE_ADMIN, ROLE_SUPERVISOR

def authorize(db, username, password):
    """Confere na hora as credenciais de um supervisor ou administrador ativo."""
    user = db.scalar(select(User).where(User.username == username, User.active.is_(True)))
    if (not user or user.role not in (ROLE_ADMIN, ROLE_SUPERVISOR)
            or not verify_password(user.password_hash, password)):
        raise PermissionError("Autorização negada. Confira o usuário e a senha do responsável.")
    return user

def list_authorizers(db):
    return db.scalars(select(User).where(User.active.is_(True),
        User.role.in_((ROLE_ADMIN, ROLE_SUPERVISOR))).order_by(User.full_name)).all()
