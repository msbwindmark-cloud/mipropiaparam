from django.core.management.base import BaseCommand
from core.models_moods import EstadoAnimo, IngredienteOrigen

class Command(BaseCommand):
    help = 'Pobla la base de datos con los estados de ánimo e ingredientes para el mapa interactivo.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('Iniciando el volcado de datos...'))

        # 1. Datos de Estados de Ánimo
        estados = [
            {
                "nombre_interno": "energetico",
                "titulo_visible": "Cansado / Sin Energía",
                "icono_class": "fas fa-bolt me-2 text-warning",
                "keywords": "multi, vitamina, energía, fuerza, cápsulas, maca, ginseng"
            },
            {
                "nombre_interno": "calma",
                "titulo_visible": "Estresado / Ansioso",
                "icono_class": "fas fa-wind me-2 text-info",
                "keywords": "magnesio, infusión, relax, sueño, ansiedad"
            },
            {
                "nombre_interno": "foco",
                "titulo_visible": "Falta de Concentración",
                "icono_class": "fas fa-brain me-2 text-danger",
                "keywords": "concentración, cerebro, estudio, omega, memoria, té, matcha"
            },
            {
                "nombre_interno": "belleza",
                "titulo_visible": "Quiero Brillar (Piel/Pelo)",
                "icono_class": "fas fa-sparkles me-2 text-success",
                "keywords": "colágeno, pelo, piel, biotina, facial, aloe"
            }
        ]

        for est in estados:
            obj, created = EstadoAnimo.objects.get_or_create(
                nombre_interno=est["nombre_interno"],
                defaults={
                    "titulo_visible": est["titulo_visible"],
                    "icono_class": est["icono_class"],
                    "keywords": est["keywords"]
                }
            )
            if created:
                self.stdout.write(f"   [+] Estado de ánimo creado: {obj.titulo_visible}")
            else:
                self.stdout.write(f"   [-] El estado '{obj.titulo_visible}' ya existía.")

        # 2. Datos de Orígenes de Ingredientes
        ingredientes = [
            {"slug": "maca", "nombre": "Maca Andina (Perú)", "coords": [-75.0152, -9.19], "info": "Nuestra Maca proviene de los Andes peruanos, pura y orgánica."},
            {"slug": "ginseng", "nombre": "Ginseng (Corea)", "coords": [127.7669, 35.9078], "info": "Ginseng coreano recolectado a mano para máxima energía."},
            {"slug": "aloe", "nombre": "Aloe Vera (Canarias)", "coords": [-15.4134, 28.1248], "info": "Aloe Vera volcánico de las Islas Canarias, España."},
            {"slug": "té", "nombre": "Té Verde (Japón)", "coords": [138.2529, 36.2048], "info": "Té Matcha de Kioto, rico en antioxidantes."},
            {"slug": "te", "nombre": "Té Verde (Japón)", "coords": [138.2529, 36.2048], "info": "Té Matcha de Kioto, rico en antioxidantes."},
            {"slug": "magnesio", "nombre": "Magnesio (Mar Muerto)", "coords": [35.5, 31.5], "info": "Magnesio puro extraído de fuentes minerales naturales."},
            {"slug": "colágeno", "nombre": "Colágeno (Francia)", "coords": [2.2137, 46.2276], "info": "Colágeno hidrolizado obtenido bajo estrictos estándares europeos."},
            {"slug": "colageno", "nombre": "Colágeno (Francia)", "coords": [2.2137, 46.2276], "info": "Colágeno hidrolizado obtenido bajo estrictos estándares europeos."},
            # NUEVAS AMPLIACIONES
            {"slug": "cúrcuma", "nombre": "Cúrcuma C3 Complex (India)", "coords": [77.5946, 12.9716], "info": "Cúrcuma estandarizada de alta biodisponibilidad cultivada en el sur de la India."},
            {"slug": "curcuma", "nombre": "Cúrcuma C3 Complex (India)", "coords": [77.5946, 12.9716], "info": "Cúrcuma estandarizada de alta biodisponibilidad cultivada en el sur de la India."},
            {"slug": "ashwagandha", "nombre": "Ashwagandha KSM-66 (India)", "coords": [74.2179, 26.0739], "info": "Raíz adaptógena pura de Rayastán, excelente para reducir los niveles de cortisol y estrés."},
            {"slug": "omega", "nombre": "Omega 3 Plus (Noruega)", "coords": [13.6413, 68.1664], "info": "Aceite de pescado ultrafiltrado obtenido de aguas frías y cristalinas de las Islas Lofoten."},
            {"slug": "argán", "nombre": "Aceite de Argán (Marruecos)", "coords": [-9.7595, 31.5085], "info": "Oro líquido de Marruecos extraído por presión en frío para la nutrición profunda de la piel."},
            {"slug": "argan", "nombre": "Aceite de Argán (Marruecos)", "coords": [-9.7595, 31.5085], "info": "Oro líquido de Marruecos extraído por presión en frío para la nutrición profunda de la piel."},
            {"slug": "espirulina", "nombre": "Espirulina Máxima (México)", "coords": [-98.9953, 19.5136], "info": "Microalga de alta densidad nutricional inspirada en los cultivos tradicionales del Valle de México."},
            {"slug": "jalea", "nombre": "Jalea Real (China)", "coords": [120.1526, 30.2674], "info": "Jalea real liofilizada recolectada en entornos ecológicos montañosos para reforzar las defensas."}
        ]

        for ing in ingredientes:
            obj, created = IngredienteOrigen.objects.get_or_create(
                slug=ing["slug"],
                defaults={
                    "nombre": ing["nombre"],
                    "longitud": ing["coords"][0],
                    "latitud": ing["coords"][1],
                    "informacion": ing["info"]
                }
            )
            if created:
                self.stdout.write(f"   [+] Origen de ingrediente creado: {obj.nombre}")
            else:
                self.stdout.write(f"   [-] El origen '{obj.nombre}' ya existía.")

        self.stdout.write(self.style.SUCCESS('¡Proceso completado con éxito! Base de datos sincronizada.'))