from datetime import datetime, timezone
import hashlib
from flask import request
from flask_jwt_extended import verify_jwt_in_request, get_jwt
from .models import AllowedDomain, ApiToken


def admin_required():
    verify_jwt_in_request()
    if get_jwt().get('role') != 'admin':
        raise PermissionError('Admin access required')


def domain_ok():
    allowed = AllowedDomain.query.filter_by(is_active=True).all()
    if not allowed:
        return True
    origin = request.headers.get('Origin') or request.headers.get('Referer')
    if not origin:
        return False
    host = origin.split('://')[-1].split('/')[0].split(':')[0].lower()
    return any(
        host == x.domain.lower() or host.endswith('.' + x.domain.lower())
        for x in allowed)


def api_token_required():
    raw = request.headers.get('X-API-Token', '')
    if not raw:
        return None, ('Missing X-API-Token', 401)
    t = ApiToken.query.filter_by(token_hash=hashlib.sha256(
        raw.encode()).hexdigest(),
        is_active=True).first()
    if not t:
        return None, ('Invalid API token', 401)
    if t.expires_at and t.expires_at.replace(
            tzinfo=timezone.utc) <= datetime.now(timezone.utc):
        return None, ('API token expired', 401)
    if not domain_ok():
        return None, ('Request domain is not allowed', 403)
    return t, None
