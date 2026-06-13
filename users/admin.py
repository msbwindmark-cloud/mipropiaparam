from django.contrib import admin
from django.utils.html import format_html
from .models import Profile

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'qr_preview')
    readonly_fields = ('qr_token', 'qr_image', 'qr_preview')

    def qr_preview(self, obj):
        if obj.qr_image:
            return format_html('<img src="{}" width="100" height="100" />', obj.qr_image.url)
        return "No QR"
    qr_preview.short_description = 'Código QR'
