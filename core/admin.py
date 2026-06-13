from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Product, ProductImage, AuditLog, Order, OrderItem
from .models_moods import EstadoAnimo, IngredienteOrigen 


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ['image', 'image_preview', 'is_main']
    readonly_fields = ['image_preview']

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="50" height="50" style="border-radius: 5px;" />', obj.image.url)
        return "No image"
    image_preview.short_description = 'Previsualización'

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'stock', 'is_active', 'image_preview', 'updated_at')
    list_filter = ('category', 'is_active', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductImageInline]
    readonly_fields = ('created_at', 'updated_at', 'created_by', 'updated_by')
    
    def image_preview(self, obj):
        main_image = obj.images.filter(is_main=True).first()
        if not main_image:
            main_image = obj.images.first()
        if main_image:
            return format_html('<img src="{}" width="50" height="50" style="border-radius: 5px;" />', main_image.image.url)
        return "No image"
    image_preview.short_description = 'Imagen'

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        obj.updated_by = request.user
        super().save_model(request, obj, form, change)

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'total_paid', 'payment_status', 'created_at')
    list_filter = ('payment_status', 'created_at')
    inlines = [OrderItemInline]
    readonly_fields = ('user', 'total_paid', 'created_at')

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('model_name', 'action', 'object_repr', 'user', 'timestamp')
    list_filter = ('action', 'model_name', 'timestamp')
    readonly_fields = ('model_name', 'object_id', 'object_repr', 'action', 'user', 'timestamp', 'changes')
    search_fields = ('object_repr', 'user__username')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(EstadoAnimo)
class EstadoAnimoAdmin(admin.ModelAdmin):
    list_display = ('titulo_visible', 'nombre_interno', 'keywords')

@admin.register(IngredienteOrigen)
class IngredienteOrigenAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'slug', 'latitud', 'longitud')