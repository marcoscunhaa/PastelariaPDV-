from datetime import date, datetime, time
from sqlalchemy import func, select
from sqlalchemy.orm import aliased
from app.database.connection import SessionLocal
from app.database.models import CashMovement, Payment, Sale, User
from app.auth.permissions import ROLE_SELLER, require_role, ROLE_ADMIN, ROLE_SUPERVISOR
from app.services.authorization import authorize

SANGRIA, DEPOSITO = "SANGRIA", "DEPOSITO"

def _totals(db, since=None):
    """Vendas válidas por forma de pagamento e movimentos de caixa, em centavos."""
    valid = [Sale.status != "CANCELADA"]
    moved = []
    if since:
        valid.append(Sale.created_at >= since); moved.append(CashMovement.created_at >= since)
    methods = dict(db.execute(select(Payment.method, func.sum(Payment.amount_cents))
        .join(Sale, Sale.id == Payment.sale_id).where(*valid).group_by(Payment.method)).all())
    paid = sum(methods.values())
    sold = db.scalar(select(func.coalesce(func.sum(Sale.total_cents), 0)).where(*valid))
    # Pagamento acima do total é troco, que sai do dinheiro.
    cash = methods.get("Dinheiro", 0) - (paid - sold)
    movements = dict(db.execute(select(CashMovement.kind, func.sum(CashMovement.amount_cents))
        .where(*moved).group_by(CashMovement.kind)).all())
    return {"dinheiro": cash, "pix": methods.get("PIX", 0),
            "debito": methods.get("Cartão de débito", 0), "credito": methods.get("Cartão de crédito", 0),
            "total": sold, "depositos": movements.get(DEPOSITO, 0), "sangrias": movements.get(SANGRIA, 0)}

def _cash_in_drawer(totals):
    return totals["dinheiro"] + totals["depositos"] - totals["sangrias"]

def cash_summary(actor, authorizer=None, password=None):
    """Saldo em dinheiro (acumulado) e totais do dia. Vendedor precisa de autorização."""
    require_role(actor, ROLE_ADMIN, ROLE_SUPERVISOR, ROLE_SELLER)
    with SessionLocal() as db:
        if actor["role"] == ROLE_SELLER: authorize(db, authorizer, password)
        everything = _totals(db)
        today = _totals(db, datetime.combine(date.today(), time.min))
    return {"saldo": _cash_in_drawer(everything), "acumulado": everything, "hoje": today}

def register_movement(actor, kind, amount_cents, reason, authorizer, password):
    require_role(actor, ROLE_ADMIN, ROLE_SUPERVISOR, ROLE_SELLER)
    if kind not in (SANGRIA, DEPOSITO): raise ValueError("Tipo de operação inválido.")
    if amount_cents <= 0: raise ValueError("Informe um valor maior que zero.")
    if not reason.strip(): raise ValueError("Informe o motivo.")
    with SessionLocal.begin() as db:
        boss = authorize(db, authorizer, password)
        if kind == SANGRIA and amount_cents > _cash_in_drawer(_totals(db)):
            raise ValueError("A sangria é maior que o dinheiro disponível no caixa.")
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
