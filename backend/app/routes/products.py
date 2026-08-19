from flask import Blueprint, request, jsonify
from ..security import api_token_required
from ..services.ingestion import ingest

products_bp = Blueprint('products', __name__)


@products_bp.post('/ingest')
def ingest_route():
    _, e = api_token_required()
    if e:
        return jsonify(error=e[0]), e[1]
    try:
        return jsonify(product=ingest(request.get_json() or {}).to_dict()), 201
    except Exception as ex:
        return jsonify(error=str(ex)), 400
