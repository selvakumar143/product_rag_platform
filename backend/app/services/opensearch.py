import os
from opensearchpy import OpenSearch


def client():
    u = os.getenv('OPENSEARCH_URL', 'http://localhost:9200').rstrip('/')
    scheme, rest = u.split('://')
    host, port = (rest.split(':', 1) +
                  (['443'] if scheme == 'https' else ['80']))[:2]
    user = os.getenv('OPENSEARCH_USERNAME')
    pw = os.getenv('OPENSEARCH_PASSWORD')
    return OpenSearch(hosts=[{
        'host': host,
        'port': int(port)
    }],
                      http_auth=(user, pw) if user else None,
                      use_ssl=scheme == 'https',
                      verify_certs=False,
                      ssl_show_warn=False)


def index():
    return os.getenv('OPENSEARCH_INDEX', 'products')


def ensure_index():
    c = client()
    n = index()
    if c.indices.exists(index=n): return
    c.indices.create(index=n,
                     body={
                         'settings': {
                             'index': {
                                 'knn': True
                             }
                         },
                         'mappings': {
                             'properties': {
                                 'product_id': {
                                     'type': 'keyword'
                                 },
                                 'title': {
                                     'type': 'text',
                                     'fields': {
                                         'keyword': {
                                             'type': 'keyword'
                                         }
                                     }
                                 },
                                 'vendor': {
                                     'type': 'keyword'
                                 },
                                 'product_type': {
                                     'type': 'keyword'
                                 },
                                 'tags': {
                                     'type': 'keyword'
                                 },
                                 'colors': {
                                     'type': 'keyword'
                                 },
                                 'sizes': {
                                     'type': 'keyword'
                                 },
                                 'price': {
                                     'type': 'float'
                                 },
                                 'inventory': {
                                     'type': 'integer'
                                 },
                                 'search_text': {
                                     'type': 'text'
                                 },
                                 'embedding': {
                                     'type':
                                     'knn_vector',
                                     'dimension':
                                     int(os.getenv('VECTOR_DIMENSION', '384')),
                                     'method': {
                                         'name': 'hnsw',
                                         'engine': 'lucene',
                                         'space_type': 'cosinesimil'
                                     }
                                 }
                             }
                         }
                     })


def put(doc, pid):
    client().index(index=index(), id=str(pid), body=doc, refresh=True)


def search(q,
           emb,
           top_k=5,
           vendor=None,
           product_type=None,
           color=None,
           min_price=None,
           max_price=None):
    c = client()
    filters = []
    if vendor: filters.append({'term': {'vendor': vendor}})
    if color: filters.append({'term': {'colors': color}})
    if min_price is not None or max_price is not None:
        r = {}
        if min_price is not None: r['gte'] = min_price
        if max_price is not None: r['lte'] = max_price
        filters.append({'range': {'price': r}})
    n = max(20, top_k * 5)
    lexical = c.search(index=index(),
                       body={
                           'size': n,
                           'query': {
                               'bool': {
                                   'must': [{
                                       'multi_match': {
                                           'query':
                                           q,
                                           'fields': [
                                               'title^5', 'product_type^3',
                                               'tags^2', 'search_text'
                                           ]
                                       }
                                   }],
                                   'filter':
                                   filters
                               }
                           }
                       })['hits']['hits']
    vector = c.search(index=index(),
                      body={
                          'size': n,
                          'query': {
                              'knn': {
                                  'embedding': {
                                      'vector': emb,
                                      'k': n
                                  }
                              }
                          }
                      })['hits']['hits']
    scores = {}
    src = {}
    for rank, h in enumerate(lexical, 1):
        scores[h['_id']] = scores.get(h['_id'], 0) + 1 / (60 + rank)
        src[h['_id']] = h
    for rank, h in enumerate(vector, 1):
        scores[h['_id']] = scores.get(h['_id'], 0) + 1 / (60 + rank)
        src.setdefault(h['_id'], h)
    out = []
    for pid, s in sorted(scores.items(), key=lambda x: x[1], reverse=True):
        x = src[pid]['_source']
        if vendor and x.get('vendor') != vendor: continue
        if color and color.lower() not in [
                str(v).lower() for v in x.get('colors', [])
        ]:
            continue
        if min_price is not None and (x.get('price') is None
                                      or x['price'] < min_price):
            continue
        if max_price is not None and (x.get('price') is None
                                      or x['price'] > max_price):
            continue
        out.append({'score': s, 'product': x})
        if len(out) >= top_k: break
    return out
