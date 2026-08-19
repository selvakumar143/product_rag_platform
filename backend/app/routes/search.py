from flask import Blueprint, request, jsonify
from ..security import api_token_required
from ..services.embedding import embed
from ..services.opensearch import search

search_bp = Blueprint('search', __name__)


@search_bp.get('')
def route():
    _, e = api_token_required()
    if e:
        return jsonify(error=e[0]), e[1]
    q = (request.args.get('q') or '').strip()
    if not q:
        return jsonify(error='q is required'), 400
    try:
        r = search(
            q, embed(q), min(int(request.args.get('top_k', 5)), 20),
            request.args.get('vendor'), request.args.get('product_type'),
            request.args.get('color'),
            float(request.args['min_price'])
            if request.args.get('min_price') else None,
            float(request.args['max_price'])
            if request.args.get('max_price') else None)
        return jsonify(query=q, results=r)
    except Exception as ex:
        return jsonify(error=str(ex)), 500
