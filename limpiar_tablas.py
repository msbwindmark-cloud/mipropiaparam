import os
import django

# 1. Configurar el entorno de Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

# 2. Importar tus modelos
from core.models import Category, Product, ProductImage

def vaciar_base_de_datos():
    print("Iniciando la limpieza de las tablas...")
    
    try:
        # Contamos cuántos registros hay antes de borrar (para el reporte)
        total_imagenes = ProductImage.objects.count()
        total_productos = Product.objects.count()
        total_categorias = Category.objects.count()

        # Borramos en orden para evitar problemas de claves foráneas (Foreign Keys)
        print("-> Eliminando imágenes de productos...")
        ProductImage.objects.all().delete()

        print("-> Eliminando productos...")
        Product.objects.all().delete()

        print("-> Eliminando categorías...")
        Category.objects.all().delete()

        print("\n--- ¡PROCESO COMPLETADO CON ÉXITO! ---")
        print(f"Se eliminaron: {total_imagenes} imágenes, {total_productos} productos y {total_categorias} categorías.")
        print("Las tablas están completamente limpias y listas para repoblar.")

    except Exception as e:
        print(f"\n[ERROR] Ocurrió un problema al limpiar las tablas: {e}")

if __name__ == '__main__':
    vaciar_base_de_datos()