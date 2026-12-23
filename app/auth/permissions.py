ROLE_ADMIN = "ADMINISTRADOR"
ROLE_SUPERVISOR = "SUPERVISOR"
ROLE_SELLER = "VENDEDOR"

def require_role(user, *allowed_roles):
    # A sessão é um dict (ver authenticate); também aceita o modelo User.
    if isinstance(user, dict):
        active, role = user.get("active", True), user.get("role")
    else:
        active, role = getattr(user, "active", False), getattr(user, "role", None)
    if not active or role not in allowed_roles:
        raise PermissionError("Você não possui permissão para realizar esta operação.")
