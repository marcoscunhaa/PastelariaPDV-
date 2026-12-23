from sqlalchemy import select
from app.database.connection import SessionLocal
from app.database.models import Product
from app.auth.permissions import ROLE_ADMIN, ROLE_SUPERVISOR, require_role

DEFAULT_CATEGORIES = ("Pastéis", "Bebidas", "Doces")

def list_categories(active_only=False):
    """Categorias padrão seguidas das criadas pelos usuários."""
    with SessionLocal() as db:
        stmt = select(Product.category).distinct()
        if active_only: stmt = stmt.where(Product.active.is_(True))
        used = set(db.scalars(stmt))
    defaults = [c for c in DEFAULT_CATEGORIES if not active_only or c in used]
    return [*defaults, *sorted(used - set(DEFAULT_CATEGORIES), key=str.casefold)]

def normalize_category(name):
    """Remove espaços sobrando e reaproveita a grafia de uma categoria já existente."""
    name = " ".join(name.split())
    for existing in list_categories():
        if existing.casefold() == name.casefold(): return existing
    return name[:1].upper() + name[1:]

def list_products(category=None, search=None, active_only=True):
    with SessionLocal() as db:
        stmt = select(Product)
        if active_only: stmt = stmt.where(Product.active.is_(True))
        if category and category != "Todas": stmt = stmt.where(Product.category == category)
        if search: stmt = stmt.where(Product.name.ilike(f"%{search}%"))
        return db.scalars(stmt.order_by(Product.name)).all()

def save_product(actor, name, category, price_cents, description="", code=None, product_id=None):
    require_role(actor, ROLE_ADMIN, ROLE_SUPERVISOR)
    category = normalize_category(category)
    if not name.strip() or not category or len(category) > 40 or category == "Todas" or price_cents <= 0:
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
