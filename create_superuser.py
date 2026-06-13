import os
import django
from django.contrib.auth import get_user_model

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print("Superuser created: admin / admin123")
else:
    User.objects.create_superuser('moha', 'msb.duck@gmail.com', '123')
    User.objects.create_superuser('simon', 'msb.coin@gmail.com', '123')
    print("Superuser already exists.")
