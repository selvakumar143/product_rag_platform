from app import create_app
from app.models import User
from app.extensions import db
from app.services.opensearch import ensure_index
from app.services.ingestion import ingest

app = create_app()
products = [{
    'id': '9464383865088',
    'title': 'Ultimate Sailor Pants',
    'body_html': (
        '<p>Crafted from CloudSoft fabric, this high-rise straight-leg '
        'silhouette offers soft, stretchy comfort. Suitable for travel, '
        'walking and work wear.</p>'
    ),
    'vendor': 'BlissClub',
    'product_type': 'Sailor Pants',
    'handle': 'ultimate-sailor-pants',
    'tags': 'Bottoms, Travel, Walk, Work Wear',
    'colors': ['Black', 'Navy'],
    'sizes': ['S', 'M', 'L', 'XL'],
    'price': 2499,
    'currency': 'INR',
    'inventory': 50
}, {
    'id': '9464383865089',
    'title': 'Everyday Comfort Joggers',
    'body_html':
    '<p>Soft everyday joggers designed for comfortable travel and walking.</p>',
    'vendor': 'BlissClub',
    'product_type': 'Joggers',
    'tags': 'Bottoms, Travel, Comfort, Walk',
    'colors': ['Black', 'Grey'],
    'sizes': ['S', 'M', 'L'],
    'price': 1999,
    'currency': 'INR',
    'inventory': 35
}]
with app.app_context():
    ensure_index()
    if not User.query.count():
        u = User(email='admin@example.com')
        u.set_password('Admin@12345')
        db.session.add(u)
        db.session.commit()
    for p in products:
        ingest(p)
    print('Seed complete')
