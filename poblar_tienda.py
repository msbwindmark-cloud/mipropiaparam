import os
import django
import random
import urllib.request  # <-- Nueva importación para descargar imágenes
from django.utils.text import slugify
from django.contrib.auth import get_user_model
from django.conf import settings  # <-- Necesario para saber dónde está tu carpeta MEDIA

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
    # Ruta absoluta hacia la carpeta media/products/
    media_products_dir = os.path.join(settings.MEDIA_ROOT, 'products')
    
    # Crear la carpeta si no existe
    if not os.path.exists(media_products_dir):
        os.makedirs(media_products_dir, exist_ok=True)
        print(f"Carpeta creada: {media_products_dir}")
    
    ruta_completa_imagen = os.path.join(media_products_dir, nombre_archivo)
    
    # Si la imagen ya existe, no la volvemos a descargar
    if not os.path.exists(ruta_completa_imagen):
        try:
            print(f"Descargando imagen de prueba para {nombre_archivo}...")
            # Usamos picsum para obtener imágenes aleatorias de productos/naturaleza (tamaño 600x600)
            url = f"https://picsum.photos/600/600?random={random.randint(1, 1000)}"
            
            # Cabecera para evitar que algunos servidores bloqueen la descarga de scripts
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req) as response, open(ruta_completa_imagen, 'wb') as out_file:
                out_file.write(response.read())
        except Exception as e:
            print(f"No se pudo descargar la imagen {nombre_archivo}: {e}")
            # Si falla el internet, creamos un archivo de texto vacío con extensión png 
            # solo para que Django no rompa al buscar el archivo.
            with open(ruta_completa_imagen, 'w') as f:
                f.write('')

def poblar_base_de_datos():
    print("Iniciando el poblamiento de la base de datos con imágenes físicas...")

    # Obtener o crear un usuario administrador
    user, created = User.objects.get_or_create(
        username='admin',
        defaults={'is_staff': True, 'is_superuser': True, 'email': 'admin@parafarmacia.com'}
    )
    if created:
        user.set_password('admin123')
        user.save()
        print("Usuario 'admin' creado (Clave: admin123).")

    # 2. Definición de Categorías
    categorias_datos = [
        {"name": "Suplementos Energéticos", "description": "Productos naturales para combatir el cansancio y mejorar la vitalidad."},
        {"name": "Relajación y Sueño", "description": "Soluciones botánicas para el estrés, ansiedad y descanso nocturno."},
        {"name": "Rendimiento Mental", "description": "Suplementos diseñados para potenciar la memoria y la concentración."},
        {"name": "Cosmética y Belleza Natural", "description": "Cuidado integral para lucir una piel, cabello y uñas radiantes."}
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
    print(f"Creadas {len(categorias_creadas)} categorías.")

    # 3. Definición de Productos
    productos_datos = [
        # --- ENERGÉTICOS ---
        {"category": "Suplementos Energéticos", "name": "Complejo Vitamínico con Maca Andina", "description": "Cápsulas con extracto puro de maca para aportar fuerza, resistencia y energía natural.", "price": 18.50, "stock": 45, "img_name": "maca.png"},
        {"category": "Suplementos Energéticos", "name": "Ginseng Coreano Puro Premium", "description": "Extracto concentrado de ginseng coreano ideal para combatir el cansancio físico.", "price": 24.90, "stock": 30, "img_name": "ginseng.png"},
        {"category": "Suplementos Energéticos", "name": "Multivitaminas Vitalidad Todo en Uno", "description": "Un aporte completo de vitaminas y minerales esenciales.", "price": 15.95, "stock": 100, "img_name": "multivitaminas.png"},
        # --- RELAJACIÓN ---
        {"category": "Relajación y Sueño", "name": "Magnesio Quelado de Alta Absorción", "description": "Suplemento mineral de magnesio puro, excelente para relajar el sistema nervioso.", "price": 14.20, "stock": 60, "img_name": "magnesio.png"},
        {"category": "Relajación y Sueño", "name": "Infusión Relax de Hierbas Naturales", "description": "Mezcla botánica con melisa y pasiflora diseñada para calmar la ansiedad.", "price": 7.50, "stock": 120, "img_name": "infusion.png"},
        {"category": "Relajación y Sueño", "name": "Cápsulas Sueño Reparador y Melatonina", "description": "Fórmula natural combinada que ayuda a regular los ciclos del sueño.", "price": 19.90, "stock": 40, "img_name": "melatonina.png"},
        # --- RENDIMIENTO MENTAL ---
        {"category": "Rendimiento Mental", "name": "Té Verde Matcha de Kioto", "description": "Té verde en polvo ceremonial rico en L-teanina, ideal para una concentración prolongada.", "price": 22.00, "stock": 25, "img_name": "matcha.png"},
        {"category": "Rendimiento Mental", "name": "Cápsulas de Omega 3 Concentrado", "description": "Ácidos grasos esenciales purificados que cuidan la memoria.", "price": 16.80, "stock": 55, "img_name": "omega3.png"},
        {"category": "Rendimiento Mental", "name": "Conector Cerebral y Memoria Avanzada", "description": "Suplemento enfocado en la claridad cognitiva y el rendimiento intelectual.", "price": 21.50, "stock": 35, "img_name": "cerebral.png"},
        # --- BELLEZA ---
        {"category": "Cosmética y Belleza Natural", "name": "Colágeno Hidrolizado con Ácido Hialurónico", "description": "Polvo soluble de colágeno premium para nutrir la piel desde dentro.", "price": 29.95, "stock": 20, "img_name": "colageno.png"},
        {"category": "Cosmética y Belleza Natural", "name": "Gel de Aloe Vera Volcánico Puro", "description": "Cuidado facial y corporal elaborado con aloe vera de las Islas Canarias.", "price": 12.40, "stock": 80, "img_name": "aloe.png"},
        {"category": "Cosmética y Belleza Natural", "name": "Biotina y Zinc para Pelo y Uñas", "description": "Tratamiento intensivo en cápsulas diseñado para frenar la caída del cabello.", "price": 13.90, "stock": 50, "img_name": "biotina.png"}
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

        # Generar o descargar físicamente el archivo de imagen
        generar_imagen_prueba(p_data["img_name"])

        if created:
            # Almacenar la relación en la base de datos apuntando al archivo real descargado
            ProductImage.objects.create(
                product=producto,
                image=f"products/{p_data['img_name']}", 
                is_main=True
            )
            print(f"Producto añadido: {producto.name}")

    print("\n¡Proceso completado! Tus datos y tus imágenes físicas ya están listos.")

if __name__ == '__main__':
    poblar_base_de_datos()