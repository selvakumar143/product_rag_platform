import json
from bs4 import BeautifulSoup
from ..extensions import db
from ..models import Product
from .embedding import embed
from .opensearch import put


def clean_html(html):
    soup = BeautifulSoup(html or '', 'html.parser')
    for t in soup(['script', 'style', 'noscript']):
        t.decompose()
    return ' '.join(soup.get_text(' ', strip=True).split())


def lst(v):
    return [str(x).strip() for x in v] if isinstance(v, list) else [
        x.strip() for x in str(v or '').split(',') if x.strip()
    ]


def ingest(raw):
    eid = str(raw.get('id', '')).strip()
    title = str(raw.get('title', '')).strip()
    if not eid or not title:
        raise ValueError('id and title are required')
    tags, colors, sizes = lst(raw.get('tags')), lst(raw.get('colors')), lst(
        raw.get('sizes'))
    clean = clean_html(raw.get('body_html'))
    text = (
        f'Product Title:\n{title}\n'
        f'Brand:\n{raw.get("vendor", "")}\n'
        f'Product Type:\n{raw.get("product_type", "")}\n'
        f'Description:\n{clean}\n'
        f'Tags:\n{", ".join(tags)}'
    )
    p = Product.query.filter_by(external_id=eid).first() or Product(
        external_id=eid)
    db.session.add(p)
    p.title = title
    p.vendor = raw.get('vendor')
    p.product_type = raw.get('product_type')
    p.handle = raw.get('handle')
    p.body_html = raw.get('body_html')
    p.clean_text = clean
    p.tags_json = json.dumps(tags)
    p.colors_json = json.dumps(colors)
    p.sizes_json = json.dumps(sizes)
    p.price = raw.get('price')
    p.currency = raw.get('currency', 'INR')
    p.inventory = raw.get('inventory')
    db.session.commit()
    put(
        {
            'product_id': eid,
            'title': title,
            'vendor': p.vendor,
            'product_type': p.product_type,
            'handle': p.handle,
            'tags': tags,
            'colors': colors,
            'sizes': sizes,
            'price': p.price,
            'currency': p.currency,
            'inventory': p.inventory,
            'search_text': text,
            'embedding': embed(text)
        }, eid)
    return p
