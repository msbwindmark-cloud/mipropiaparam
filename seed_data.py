import os
import django
from django.utils.text import slugify

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from core.models import Category, Product

def seed():
    categories = ['Vitaminas', 'Suplementos Deportivos', 'Cuidado Facial', 'Infusiones Naturales']
    
    for cat_name in categories:
        Category.objects.get_or_create(
            name=cat_name,
            slug=slugify(cat_name),
            description=f"Productos destacados de {cat_name}"
        )
    
    vits = Category.objects.get(name='Vitaminas')
    Product.objects.get_or_create(
        category=vits,
        name='Multivitamínico Mega 30 Cápsulas',
        slug='multivitaminico-mega-30',
        description='Un complejo completo de vitaminas A-Z para energía diaria y sistema inmune.',
        price=19.90,
        stock=50
    )

    sports = Category.objects.get(name='Suplementos Deportivos')
    Product.objects.get_or_create(
        category=sports,
        name='Proteína aislada de Suero 1kg',
        slug='proteina-aislada-1kg',
        description='Máxima pureza para recuperación muscular rápida post-entrenamiento.',
        price=34.50,
        stock=20
    )

    print("Data seeded successfully!")

if __name__ == '__main__':
    seed()
