from datetime import date, datetime, time, timedelta
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.database.connection import SessionLocal
from app.database.models import Product, Sale, SaleItem, Payment, SaleCancellation, User
from app.services.authorization import authorize
from app.auth.permissions import ROLE_ADMIN, ROLE_SUPERVISOR, ROLE_SELLER, require_role

def finalize_sale(actor, cart, payments):
    require_role(actor, ROLE_ADMIN, ROLE_SUPERVISOR, ROLE_SELLER)
    if not cart: raise ValueError("Adicione pelo menos um produto.")
    if not payments or any(int(p["amount_cents"]) <= 0 for p in payments):
        raise ValueError("Informe pagamentos válidos.")
    with SessionLocal.begin() as db:
        sale = Sale(user_id=actor["id"], total_cents=0)
        total = 0
        db.add(sale)
        for product_id, quantity in cart.items():
            if int(quantity) <= 0: raise ValueError("Quantidade inválida.")
            product = db.get(Product, int(product_id))
            if not product or not product.active: raise ValueError("Um produto do pedido está indisponível.")
            subtotal = product.price_cents * int(quantity)
            total += subtotal
            sale.items.append(SaleItem(product_id=product.id, product_name=product.name,
                quantity=int(quantity), unit_price_cents=product.price_cents, subtotal_cents=subtotal))
        if sum(int(p["amount_cents"]) for p in payments) < total:
            raise ValueError("O valor pago é inferior ao total da venda.")
        sale.total_cents = total
        for p in payments:
            sale.payments.append(Payment(method=p["method"], amount_cents=int(p["amount_cents"])))
        db.flush()  # gera o número da venda antes de devolvê-lo
        return sale.id, total

def list_sales(actor, start=None, end=None):
    """Vendas do período (padrão: hoje); vendedores veem apenas as próprias."""
    start = start or date.today()
    end = end or start
    if start > end: start, end = end, start
    stmt = (select(Sale, User.full_name, SaleCancellation.reason)
            .join(User, User.id == Sale.user_id)
            .outerjoin(SaleCancellation, SaleCancellation.sale_id == Sale.id)
            .options(selectinload(Sale.items), selectinload(Sale.payments))
            .where(Sale.created_at >= datetime.combine(start, time.min),
                   Sale.created_at < datetime.combine(end + timedelta(days=1), time.min))
            .order_by(Sale.id.desc()))
    if actor["role"] == ROLE_SELLER: stmt = stmt.where(Sale.user_id == actor["id"])
    with SessionLocal() as db:
        return db.execute(stmt).all()

def cancel_sale(actor, sale_id, reason, authorizer, password):
    require_role(actor, ROLE_ADMIN, ROLE_SUPERVISOR, ROLE_SELLER)
    if not reason.strip(): raise ValueError("Informe o motivo do cancelamento.")
    with SessionLocal.begin() as db:
        boss = authorize(db, authorizer, password)
        sale = db.get(Sale, sale_id)
        if not sale: raise ValueError("Venda não encontrada.")
        if actor["role"] == ROLE_SELLER and sale.user_id != actor["id"]:
            raise PermissionError("Vendedores só podem cancelar as próprias vendas.")
        if sale.status == "CANCELADA": raise ValueError("Esta venda já foi cancelada.")
        sale.status = "CANCELADA"
        db.add(SaleCancellation(sale_id=sale.id, reason=reason.strip(),
                                requested_by=actor["id"], authorized_by=boss.id))
