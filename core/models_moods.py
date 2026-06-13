from django.db import models
from django.contrib.auth.models import User
from django.conf import settings
from .models import Product



class EstadoAnimo(models.Model):
    nombre_interno = models.CharField(max_length=50, unique=True, help_text="Ej: energetico, calma, foco, belleza")
    titulo_visible = models.CharField(max_length=100, help_text="Ej: Cansado / Sin Energía")
    icono_class = models.CharField(max_length=50, help_text="Clase de FontAwesome. Ej: fas fa-bolt text-warning")
    keywords = models.TextField(help_text="Palabras clave separadas por comas. Ej: multi, vitamina, energía, maca")

    def __str__(self):
        return self.titulo_visible
    
    class Meta:
        verbose_name = "Estado de Ánimo"
        verbose_name_plural = "Estados de Ánimo"


class IngredienteOrigen(models.Model):
    slug = models.SlugField(max_length=50, unique=True, help_text="El término exacto que buscará en el texto (ej: maca, ginseng, te)")
    nombre = models.CharField(max_length=100, help_text="Ej: Maca Andina (Perú)")
    longitud = models.FloatField(help_text="Coordenada X (Longitud). Ej: -75.0152")
    latitud = models.FloatField(help_text="Coordenada Y (Latitud). Ej: -9.19")
    informacion = models.TextField(help_text="Texto descriptivo que saldrá en el mapa al hacer clic.")

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Origen de Ingrediente"
        verbose_name_plural = "Orígenes de Ingredientes"