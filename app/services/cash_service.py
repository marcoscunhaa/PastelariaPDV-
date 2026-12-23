from sqlalchemy import select
from sqlalchemy.orm import aliased
from app.database.connection import SessionLocal
from app.database.models import CashMovement, User
from app.auth.permissions import ROLE_SELLER, require_role, ROLE_ADMIN, ROLE_SUPERVISOR
from app.services.authorization import authorize

SANGRIA, DEPOSITO = "SANGRIA", "DEPOSITO"

def register_movement(actor, kind, amount_cents, reason, authorizer, password):
    require_role(actor, ROLE_ADMIN, ROLE_SUPERVISOR, ROLE_SELLER)
    if kind not in (SANGRIA, DEPOSITO): raise ValueError("Tipo de operação inválido.")
    if amount_cents <= 0: raise ValueError("Informe um valor maior que zero.")
    if not reason.strip(): raise ValueError("Informe o motivo.")
    with SessionLocal.begin() as db:
        boss = authorize(db, authorizer, password)
        db.add(CashMovement(kind=kind, amount_cents=amount_cents, reason=reason.strip(),
                            user_id=actor["id"], authorized_by=boss.id))

def list_movements(actor):
    """Vendedores veem apenas as próprias operações."""
    boss = aliased(User)
    stmt = (select(CashMovement, User.full_name, boss.full_name)
            .join(User, User.id == CashMovement.user_id)
            .join(boss, boss.id == CashMovement.authorized_by)
            .order_by(CashMovement.id.desc()))
    if actor["role"] == ROLE_SELLER: stmt = stmt.where(CashMovement.user_id == actor["id"])
    with SessionLocal() as db:
        return db.execute(stmt).all()
