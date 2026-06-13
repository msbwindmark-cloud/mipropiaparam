from django.db import models
from django.contrib.auth.models import User
import uuid
import qrcode
from io import BytesIO
from django.core.files import File

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    qr_token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    qr_image = models.ImageField(upload_to='qr_codes/', blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.qr_image:
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(str(self.qr_token))
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            
            blob = BytesIO()
            img.save(blob, 'PNG')
            self.qr_image.save(f'qr_{self.user.username}.png', File(blob), save=False)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Perfil de {self.user.username}"
