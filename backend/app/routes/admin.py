from datetime import datetime, timedelta, timezone

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from ..extensions import db
from ..models import User, Setting, ApiToken, AllowedDomain
from ..security import admin_required
from ..services.llm.factory import get_llm_provider, PROVIDERS


admin_bp = Blueprint("admin", __name__)


@admin_bp.get("/me")
@jwt_required()
def me():
    from flask_jwt_extended import get_jwt
    return jsonify(get_jwt())


@admin_bp.get("/settings")
@jwt_required()
def get_settings():
    admin_required()

    settings = Setting.query.order_by(
        Setting.key
    ).all()

    return jsonify({
        "settings": [
            {
                "key": x.key,
                "value": "***" if x.is_secret else x.value,
                "is_secret": x.is_secret,
            }
            for x in settings
        ]
    })


@admin_bp.put("/settings")
@jwt_required()
def update_settings():
    admin_required()

    data = request.get_json(silent=True) or {}

    allowed_keys = {
        "OPENSEARCH_URL",
        "OPENSEARCH_USERNAME",
        "OPENSEARCH_PASSWORD",
        "OPENSEARCH_INDEX",
        "LLM_PROVIDER",
        "LLM_MODEL",
        "LLM_BASE_URL",
        "LLM_API_KEY",
        "LLM_TEMPERATURE",
        "LLM_MAX_TOKENS",
        "OLLAMA_URL",
        "OLLAMA_MODEL",
        "EMBEDDING_MODEL",
        "AWS_REGION",
    }

    secret_keys = {
        "OPENSEARCH_PASSWORD",
        "LLM_API_KEY",
    }

    for key, value in data.items():
        if key not in allowed_keys:
            continue

        item = Setting.query.filter_by(
            key=key
        ).first()

        if not item:
            item = Setting(
                key=key,
                is_secret=key in secret_keys,
            )
            db.session.add(item)

        if item.is_secret and value == "***":
            continue

        item.value = str(value)

    db.session.commit()

    return jsonify({"message": "Settings saved"})


@admin_bp.get("/llm/providers")
@jwt_required()
def llm_providers():
    admin_required()

    return jsonify({
        "providers": [
            {
                "id": "ollama",
                "name": "Ollama / Local",
                "requires_api_key": False,
                "default_model": "llama3.2:3b",
            },
            {
                "id": "openai",
                "name": "OpenAI",
                "requires_api_key": True,
                "default_model": "gpt-4.1-mini",
            },
            {
                "id": "anthropic",
                "name": "Anthropic / Claude",
                "requires_api_key": True,
                "default_model": "claude-3-5-haiku-latest",
            },
            {
                "id": "gemini",
                "name": "Google Gemini",
                "requires_api_key": True,
                "default_model": "gemini-2.0-flash",
            },
            {
                "id": "bedrock",
                "name": "AWS Bedrock",
                "requires_api_key": False,
                "default_model": "anthropic.claude-3-5-haiku-20241022-v1:0",
            },
        ]
    })


@admin_bp.get("/llm/config")
@jwt_required()
def llm_config():
    admin_required()

    rows = {
        x.key: x
        for x in Setting.query.all()
    }

    provider = rows.get("LLM_PROVIDER")
    model = rows.get("LLM_MODEL")
    base_url = rows.get("LLM_BASE_URL")
    temperature = rows.get("LLM_TEMPERATURE")
    max_tokens = rows.get("LLM_MAX_TOKENS")
    api_key = rows.get("LLM_API_KEY")

    return jsonify({
        "provider": provider.value if provider else "ollama",
        "model": model.value if model else "llama3.2:3b",
        "base_url": base_url.value if base_url else "",
        "temperature": (
            float(temperature.value)
            if temperature and temperature.value
            else 0.2
        ),
        "max_tokens": (
            int(max_tokens.value)
            if max_tokens and max_tokens.value
            else 1000
        ),
        "has_api_key": bool(
            api_key and api_key.value
        ),
    })


@admin_bp.put("/llm/config")
@jwt_required()
def save_llm_config():
    admin_required()

    data = request.get_json(silent=True) or {}

    provider = str(
        data.get("provider", "ollama")
    ).lower()

    if provider not in PROVIDERS:
        return jsonify({
            "error": f"Unsupported provider: {provider}"
        }), 400

    values = {
        "LLM_PROVIDER": provider,
        "LLM_MODEL": data.get("model", ""),
        "LLM_BASE_URL": data.get("base_url", ""),
        "LLM_TEMPERATURE": data.get("temperature", 0.2),
        "LLM_MAX_TOKENS": data.get("max_tokens", 1000),
    }

    if data.get("api_key") not in (None, "", "***"):
        values["LLM_API_KEY"] = data["api_key"]

    secret_keys = {"LLM_API_KEY"}

    for key, value in values.items():
        item = Setting.query.filter_by(
            key=key
        ).first()

        if not item:
            item = Setting(
                key=key,
                is_secret=key in secret_keys,
            )
            db.session.add(item)

        item.value = str(value)

    db.session.commit()

    return jsonify({
        "message": "LLM configuration saved"
    })


@admin_bp.post("/llm/test")
@jwt_required()
def test_llm():
    admin_required()

    data = request.get_json(silent=True) or {}

    try:
        provider = get_llm_provider(
            provider=data.get("provider") or None,
            model=data.get("model") or None,
            api_key=data.get("api_key")
            if data.get("api_key") not in ("", "***")
            else None,
            base_url=data.get("base_url") or None,
            temperature=data.get("temperature"),
            max_tokens=data.get("max_tokens"),
        )

        ok = provider.test_connection()

        return jsonify({
            "ok": ok,
            "provider": provider.provider_name,
            "model": provider.model,
        })

    except Exception as exc:
        return jsonify({
            "ok": False,
            "error": str(exc),
        }), 400


@admin_bp.get("/domains")
@jwt_required()
def get_domains():
    admin_required()

    items = AllowedDomain.query.order_by(
        AllowedDomain.domain
    ).all()

    return jsonify({
        "domains": [
            {
                "id": x.id,
                "domain": x.domain,
                "is_active": x.is_active,
            }
            for x in items
        ]
    })


@admin_bp.post("/domains")
@jwt_required()
def add_domain():
    admin_required()

    data = request.get_json(silent=True) or {}
    domain = (data.get("domain") or "").strip().lower()

    if not domain:
        return jsonify({"error": "domain is required"}), 400

    item = AllowedDomain.query.filter_by(
        domain=domain
    ).first()

    if not item:
        item = AllowedDomain(
            domain=domain
        )
        db.session.add(item)
        db.session.commit()

    return jsonify({
        "id": item.id,
        "domain": item.domain,
        "is_active": item.is_active,
    }), 201


@admin_bp.delete("/domains/<int:domain_id>")
@jwt_required()
def delete_domain(domain_id):
    admin_required()

    item = db.session.get(
        AllowedDomain,
        domain_id
    )

    if not item:
        return jsonify({"error": "Not found"}), 404

    db.session.delete(item)
    db.session.commit()

    return jsonify({"message": "Deleted"})


@admin_bp.post("/tokens")
@jwt_required()
def create_token():
    admin_required()

    data = request.get_json(silent=True) or {}

    name = (data.get("name") or "Website").strip()
    days = int(data.get("expires_in_days", 30))

    raw, digest = ApiToken.generate()

    item = ApiToken(
        name=name,
        token_hash=digest,
        token_prefix=raw[:12],
        expires_at=(
            datetime.now(timezone.utc)
            + timedelta(days=days)
            if days > 0
            else None
        ),
    )

    db.session.add(item)
    db.session.commit()

    return jsonify({
        "id": item.id,
        "name": item.name,
        "token": raw,
        "expires_at": item.expires_at.isoformat()
        if item.expires_at else None,
    }), 201


@admin_bp.get("/tokens")
@jwt_required()
def list_tokens():
    admin_required()

    items = ApiToken.query.order_by(
        ApiToken.created_at.desc()
    ).all()

    return jsonify({
        "tokens": [
            {
                "id": x.id,
                "name": x.name,
                "prefix": x.token_prefix,
                "is_active": x.is_active,
                "expires_at": x.expires_at.isoformat()
                if x.expires_at else None,
            }
            for x in items
        ]
    })


@admin_bp.patch("/tokens/<int:token_id>")
@jwt_required()
def toggle_token(token_id):
    admin_required()

    item = db.session.get(
        ApiToken,
        token_id
    )

    if not item:
        return jsonify({"error": "Not found"}), 404

    data = request.get_json(silent=True) or {}

    if "is_active" in data:
        item.is_active = bool(
            data["is_active"]
        )

    db.session.commit()

    return jsonify({
        "id": item.id,
        "is_active": item.is_active,
    })


@admin_bp.get("/health")
@jwt_required()
def health():
    admin_required()

    from ..services.opensearch import get_client

    try:
        info = get_client().info()
        opensearch = {
            "ok": True,
            "version": info.get("version", {}).get("number"),
        }
    except Exception as exc:
        opensearch = {
            "ok": False,
            "error": str(exc),
        }

    return jsonify({"opensearch": opensearch})


@admin_bp.post("/bootstrap")
def bootstrap():
    if User.query.count() > 0:
        return jsonify({
            "error": "Bootstrap is already completed"
        }), 409

    data = request.get_json(silent=True) or {}

    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or len(password) < 8:
        return jsonify({
            "error": "Email and password (8+ chars) are required"
        }), 400

    user = User(
        email=email,
        role="admin",
    )
    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    return jsonify({
        "message": "Admin created"
    }), 201
