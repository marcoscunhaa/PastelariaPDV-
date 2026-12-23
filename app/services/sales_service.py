from app.database.connection import SessionLocal
from app.database.models import Product, Sale, SaleItem, Payment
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
