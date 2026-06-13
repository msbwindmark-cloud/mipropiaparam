import os
import django
import random
import urllib.request  
from django.utils.text import slugify
from django.contrib.auth import get_user_model
from django.conf import settings  

# 1. Configurar el entorno de Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')  
django.setup()

from core.models import Category, Product, ProductImage  

User = get_user_model()

def generar_imagen_prueba(nombre_archivo):
    """
    Crea la carpeta de destino y descarga una imagen de marcador de posición
    si no existe ya en el disco.
    """
    media_products_dir = os.path.join(settings.MEDIA_ROOT, 'products')
    
    if not os.path.exists(media_products_dir):
        os.makedirs(media_products_dir, exist_ok=True)
        print(f"Carpeta creada: {media_products_dir}")
        
    ruta_completa_imagen = os.path.join(media_products_dir, nombre_archivo)
    
    if not os.path.exists(ruta_completa_imagen):
        try:
            print(f"Descargando imagen de prueba para {nombre_archivo}...")
            url = f"https://picsum.photos/600/600?random={random.randint(1, 1000)}"
            
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req) as response, open(ruta_completa_imagen, 'wb') as out_file:
                out_file.write(response.read())
        except Exception as e:
            print(f"No se pudo descargar la imagen {nombre_archivo}: {e}")
            with open(ruta_completa_imagen, 'w') as f:
                f.write('')

def poblar_base_de_datos():
    print("Iniciando el poblamiento ampliado de la base de datos (24 Productos)...")

    # Obtener o crear un usuario administrador
    user, created = User.objects.get_or_create(
        username='admin',
        defaults={'is_staff': True, 'is_superuser': True, 'email': 'admin@parafarmacia.com'}
    )
    if created:
        user.set_password('admin123')
        user.save()
        print("Usuario 'admin' creado (Clave: admin123).")

    # 2. Definición de Categorías (¡Ampliadas a 6!)
    categorias_datos = [
        {"name": "Suplementos Energéticos", "description": "Productos naturales para combatir el cansancio y mejorar la vitalidad."},
        {"name": "Relajación y Sueño", "description": "Soluciones botánicas para el estrés, ansiedad y descanso nocturno."},
        {"name": "Rendimiento Mental", "description": "Suplementos diseñados para potenciar la memoria y la concentración."},
        {"name": "Cosmética y Belleza Natural", "description": "Cuidado integral para lucir una piel, cabello y uñas radiantes."},
        {"name": "Nutrición y Control de Peso", "description": "Superalimentos y complementos para mantener tu línea de forma saludable."},
        {"name": "Defensas e Inmunidad", "description": "Vitaminas y extractos naturales para fortalecer tu sistema inmunológico."}
    ]

    categorias_creadas = {}
    for cat in categorias_datos:
        obj, _ = Category.objects.get_or_create(
            name=cat["name"],
            defaults={
                "description": cat["description"],
                "slug": slugify(cat["name"])
            }
        )
        categorias_creadas[cat["name"]] = obj
    print(f"Sincronizadas {len(categorias_creadas)} categorías.")

    # 3. Definición de Productos (¡24 productos espectaculares!)
    productos_datos = [
        # --- ENERGÉTICOS ---
        {"category": "Suplementos Energéticos", "name": "Complejo Vitamínico con Maca Andina", "description": "Cápsulas con extracto puro de maca para aportar fuerza, resistencia y energía natural.", "price": 18.50, "stock": 45, "img_name": "maca.png"},
        {"category": "Suplementos Energéticos", "name": "Ginseng Coreano Puro Premium", "description": "Extracto concentrado de ginseng coreano ideal para combatir el cansancio físico y recuperar la fuerza.", "price": 24.90, "stock": 30, "img_name": "ginseng.png"},
        {"category": "Suplementos Energéticos", "name": "Multivitaminas Vitalidad Todo en Uno", "description": "Un aporte completo de vitaminas y minerales esenciales para el rendimiento diario.", "price": 15.95, "stock": 100, "img_name": "multivitaminas.png"},
        {"category": "Suplementos Energéticos", "name": "Cápsulas de Coenzima Q10 Celular", "description": "Potente antioxidante celular que optimiza la producción de energía y disminuye la fatiga.", "price": 21.10, "stock": 40, "img_name": "coenzima.png"},

        # --- RELAJACIÓN Y SUEÑO ---
        {"category": "Relajación y Sueño", "name": "Magnesio Quelado de Alta Absorción", "description": "Suplemento mineral de magnesio puro, excelente para relajar el sistema muscular y aliviar el estrés.", "price": 14.20, "stock": 60, "img_name": "magnesio.png"},
        {"category": "Relajación y Sueño", "name": "Infusión Relax de Hierbas Naturales", "description": "Mezcla botánica con melisa y pasiflora diseñada para calmar la ansiedad y desconectar.", "price": 7.50, "stock": 120, "img_name": "infusion.png"},
        {"category": "Relajación y Sueño", "name": "Cápsulas Sueño Reparador y Melatonina", "description": "Fórmula natural combinada con melatonina pura que ayuda a regular los ciclos del sueño profundo.", "price": 19.90, "stock": 40, "img_name": "melatonina.png"},
        {"category": "Relajación y Sueño", "name": "Extracto de Valeriana Concentrada", "description": "Gotas botánicas puras ideales para periodos de alto estrés nocturno y relax inmediato.", "price": 11.25, "stock": 75, "img_name": "valeriana.png"},

        # --- RENDIMIENTO MENTAL ---
        {"category": "Rendimiento Mental", "name": "Té Verde Matcha de Kioto", "description": "Té verde en polvo ceremonial rico en L-teanina, ideal para una concentración mental prolongada.", "price": 22.00, "stock": 25, "img_name": "matcha.png"},
        {"category": "Rendimiento Mental", "name": "Cápsulas de Omega 3 Concentrado", "description": "Ácidos grasos esenciales purificados que cuidan la memoria y potencian las conexiones cerebrales.", "price": 16.80, "stock": 55, "img_name": "omega3.png"},
        {"category": "Rendimiento Mental", "name": "Conector Cerebral y Memoria Avanzada", "description": "Suplemento enfocado en la claridad cognitiva, el foco en el estudio y el rendimiento intelectual.", "price": 21.50, "stock": 35, "img_name": "cerebral.png"},
        {"category": "Rendimiento Mental", "name": "Ginkgo Biloba Activo 6000mg", "description": "Extracto estandarizado que apoya el riego sanguíneo periférico optimizando el foco y la memoria.", "price": 13.40, "stock": 48, "img_name": "ginkgo.png"},

        # --- COSMÉTICA Y BELLEZA NATURAL ---
        {"category": "Cosmética y Belleza Natural", "name": "Colágeno Hidrolizado con Ácido Hialurónico", "description": "Polvo soluble de colágeno premium para nutrir la piel, rejuvenecer tejidos y dar brillo.", "price": 29.95, "stock": 20, "img_name": "colageno.png"},
        {"category": "Cosmética y Belleza Natural", "name": "Gel de Aloe Vera Volcánico Puro", "description": "Cuidado facial y corporal elaborado con aloe vera de las Islas Canarias. Hidratación máxima.", "price": 12.40, "stock": 80, "img_name": "aloe.png"},
        {"category": "Cosmética y Belleza Natural", "name": "Biotina y Zinc para Pelo y Uñas", "description": "Tratamiento intensivo en cápsulas diseñado para frenar la caída del pelo y fortalecer uñas.", "price": 13.90, "stock": 50, "img_name": "biotina.png"},
        {"category": "Cosmética y Belleza Natural", "name": "Aceite de Argán de Marruecos Prensado en Frío", "description": "Aceite puro certificado orgánico para una nutrición capilar y reparación cutánea profunda.", "price": 17.80, "stock": 30, "img_name": "argan.png"},

        # --- NUTRICIÓN Y CONTROL DE PESO ---
        {"category": "Nutrición y Control de Peso", "name": "Espirulina Orgánica en Polvo", "description": "Superalimento rico en proteínas veganas, hierro y clorofila para tus batidos diarios nutricionales.", "price": 14.50, "stock": 90, "img_name": "espirulina.png"},
        {"category": "Nutrición y Control de Peso", "name": "Extracto de Café Verde Quemador", "description": "Complemento alimenticio que ayuda a acelerar el metabolismo graso de forma natural.", "price": 18.90, "stock": 40, "img_name": "cafeverde.png"},
        {"category": "Nutrición y Control de Peso", "name": "Chitosán Bloqueador de Grasas", "description": "Fibra marina de origen natural que ayuda a capturar las grasas durante las comidas copiosas.", "price": 15.60, "stock": 65, "img_name": "chitosan.png"},
        {"category": "Nutrición y Control de Peso", "name": "Infusión Drenante Anti-Retención", "description": "Mezcla de cola de caballo y té verde diseñada para la eliminación de líquidos acumulados.", "price": 6.90, "stock": 110, "img_name": "drenante.png"},

        # --- DEFENSAS E INMUNIDAD ---
        {"category": "Defensas e Inmunidad", "name": "Vitamina C Pura con Escaramujo", "description": "Aporte diario de 1000mg de vitamina C reforzado para blindar tu sistema inmune frente a resfriados.", "price": 12.50, "stock": 85, "img_name": "vitaminac.png"},
        {"category": "Defensas e Inmunidad", "name": "Equinácea y Própolis Defensas Plus", "description": "Antibiótico natural de las abejas combinado con plantas para proteger tu garganta en invierno.", "price": 14.95, "stock": 50, "img_name": "equinacea.png"},
        {"category": "Defensas e Inmunidad", "name": "Jalea Real Fresca 2000mg", "description": "Ampollas de jalea real pura ideales para los cambios de estación y defensas bajas.", "price": 19.85, "stock": 40, "img_name": "jaleareal.png"},
        {"category": "Defensas e Inmunidad", "name": "Suplemento de Zinc y Vitamina D3", "description": "Combinación mineral y vitamínica indispensable para mantener la respuesta inmune activa.", "price": 11.50, "stock": 70, "img_name": "zincd3.png"}
    ]

    # 4. Insertar Productos y Descargar Imágenes
    for p_data in productos_datos:
        categoria_obj = categorias_creadas[p_data["category"]]
        
        producto, created = Product.objects.get_or_create(
            name=p_data["name"],
            defaults={
                "category": categoria_obj,
                "slug": slugify(p_data["name"]),
                "description": p_data["description"],
                "price": p_data["price"],
                "stock": p_data["stock"],
                "is_active": True,
                "created_by": user,
                "updated_by": user
            }
        )

        # Descargar físicamente el archivo si no existe
        generar_imagen_prueba(p_data["img_name"])

        if created:
            ProductImage.objects.create(
                product=producto,
                image=f"products/{p_data['img_name']}", 
                is_main=True
            )
            print(f"Producto añadido: {producto.name}")

    print("\n¡Catálogo extendido con éxito! 24 productos y 6 categorías listos.")

if __name__ == '__main__':
    poblar_base_de_datos()