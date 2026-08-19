# from backend.app.routes.auth import bp
from flask import Blueprint, jsonify
from ..security import api_token_required
from ..models import Product
# pyrefly: ignore [missing-import]
from ..services.llm.summary import generate_summary

summary_bp = Blueprint('summary', __name__)


@summary_bp.get('/<external_id>/summary')
def route(external_id):
    _, e = api_token_required()
    if e:
        return jsonify(error=e[0]), e[1]
    p = Product.query.filter_by(external_id=external_id).first()
    if not p:
        return jsonify(error='Product not found'), 404
    try:
        return jsonify(product_id=p.external_id,
                       title=p.title,
                       summary=generate_summary(p))
    except Exception as ex:
        return jsonify(error=str(ex)), 500
