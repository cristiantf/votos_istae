from src import db
from src.models import AuditLog
from flask import request
from flask_login import current_user

def log_action_in_db(action, target=None, user_id=None):
    """
    Guarda un registro de auditoría en la base de datos de manera segura.
    No interrumpe el flujo si ocurre un error.
    """
    try:
        if not user_id:
            user_id = current_user.id if current_user and current_user.is_authenticated else None
        
        # En entornos proxy, X-Forwarded-For contiene la IP real
        ip_address = request.headers.get('X-Forwarded-For', request.remote_addr)
        if ip_address and ',' in ip_address:
            ip_address = ip_address.split(',')[0].strip()
            
        log = AuditLog(
            user_id=user_id,
            action=action,
            target=target,
            ip_address=ip_address
        )
        db.session.add(log)
        db.session.commit()
    except Exception as e:
        print(f"[AUDIT LOG ERROR] Fallo al registrar auditoría: {e}")
        db.session.rollback()
