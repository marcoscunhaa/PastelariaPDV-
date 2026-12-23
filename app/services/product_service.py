from sqlalchemy import select
from app.database.connection import SessionLocal
from app.database.models import Product
from app.auth.permissions import ROLE_ADMIN, ROLE_SUPERVISOR, require_role

def list_products(category=None, search=None, active_only=True):
    with SessionLocal() as db:
        stmt = select(Product)
        if active_only: stmt = stmt.where(Product.active.is_(True))
        if category and category != "Todas": stmt = stmt.where(Product.category == category)
        if search: stmt = stmt.where(Product.name.ilike(f"%{search}%"))
        return db.scalars(stmt.order_by(Product.name)).all()

def save_product(actor, name, category, price_cents, description="", code=None, product_id=None):
    require_role(actor, ROLE_ADMIN, ROLE_SUPERVISOR)
    if not name.strip() or category not in ("Pastéis", "Bebidas", "Doces") or price_cents <= 0:
        raise ValueError("Confira nome, categoria e preço do produto.")
    with SessionLocal.begin() as db:
        product = db.get(Product, product_id) if product_id else Product()
        if product_id and not product: raise ValueError("Produto não encontrado.")
        product.name, product.category = name.strip(), category
        product.price_cents, product.description, product.code = price_cents, description, code
        product.active = True
        db.add(product)

def deactivate_product(actor, product_id):
    require_role(actor, ROLE_ADMIN, ROLE_SUPERVISOR)
    with SessionLocal.begin() as db:
        product = db.get(Product, product_id)
        if not product: raise ValueError("Produto não encontrado.")
        product.active = False
