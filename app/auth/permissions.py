ROLE_ADMIN = "ADMINISTRADOR"
ROLE_SUPERVISOR = "SUPERVISOR"
ROLE_SELLER = "VENDEDOR"

def require_role(user, *allowed_roles):
    if user is None or not user.active or user.role not in allowed_roles:
        raise PermissionError("Você não possui permissão para realizar esta operação.")
