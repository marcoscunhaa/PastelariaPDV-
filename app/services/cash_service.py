from datetime import date, datetime, time
from sqlalchemy import func, select
from sqlalchemy.orm import aliased
from app.database.connection import SessionLocal
from app.database.models import CashMovement, Payment, Sale, SaleCancellation, User
from app.auth.permissions import ROLE_SELLER, require_role, ROLE_ADMIN, ROLE_SUPERVISOR
from app.services.authorization import authorize

SANGRIA, DEPOSITO = "SANGRIA", "DEPOSITO"

def _today_totals(db):
    """Valores do dia em centavos; tudo recomeça do zero à meia-noite."""
    start = datetime.combine(date.today(), time.min)
    valid = [Sale.status != "CANCELADA", Sale.created_at >= start]
    methods = dict(db.execute(select(Payment.method, func.sum(Payment.amount_cents))
        .join(Sale, Sale.id == Payment.sale_id).where(*valid).group_by(Payment.method)).all())
    sold = db.scalar(select(func.coalesce(func.sum(Sale.total_cents), 0)).where(*valid))
    # Pagamento acima do total é troco, que sai do dinheiro.
    cash = methods.get("Dinheiro", 0) - (sum(methods.values()) - sold)
    movements = dict(db.execute(select(CashMovement.kind, func.sum(CashMovement.amount_cents))
        .where(CashMovement.created_at >= start).group_by(CashMovement.kind)).all())

    cancellations, refunds = [], 0
    stmt = (select(SaleCancellation, Sale)
            .join(Sale, Sale.id == SaleCancellation.sale_id)
            .where(SaleCancellation.created_at >= start)
            .order_by(SaleCancellation.id.desc()))
    for cancel, sale in db.execute(stmt).all():
        cancellations.append({"venda": sale.id, "valor": sale.total_cents,
                              "motivo": cancel.reason, "hora": cancel.created_at})
        # Venda de outro dia devolvida hoje: o dinheiro sai do caixa de hoje.
        if sale.created_at < start:
            paid = sum(p.amount_cents for p in sale.payments)
            in_cash = sum(p.amount_cents for p in sale.payments if p.method == "Dinheiro")
            if in_cash: refunds += in_cash - (paid - sale.total_cents)

    totals = {"dinheiro": cash, "pix": methods.get("PIX", 0),
              "debito": methods.get("Cartão de débito", 0), "credito": methods.get("Cartão de crédito", 0),
              "total": sold, "depositos": movements.get(DEPOSITO, 0),
              "sangrias": movements.get(SANGRIA, 0), "estornos": refunds,
              "cancelamentos": cancellations}
    totals["saldo"] = cash + totals["depositos"] - totals["sangrias"] - refunds
    return totals

def cash_summary(actor):
    """Resumo do dia, liberado para todos os perfis."""
    require_role(actor, ROLE_ADMIN, ROLE_SUPERVISOR, ROLE_SELLER)
    with SessionLocal() as db:
        return _today_totals(db)

def register_movement(actor, kind, amount_cents, reason, authorizer, password):
    require_role(actor, ROLE_ADMIN, ROLE_SUPERVISOR, ROLE_SELLER)
    if kind not in (SANGRIA, DEPOSITO): raise ValueError("Tipo de operação inválido.")
    if amount_cents <= 0: raise ValueError("Informe um valor maior que zero.")
    if not reason.strip(): raise ValueError("Informe o motivo.")
    with SessionLocal.begin() as db:
        boss = authorize(db, authorizer, password)
        if kind == SANGRIA and amount_cents > _today_totals(db)["saldo"]:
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
