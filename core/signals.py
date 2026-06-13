from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Product, AuditLog

@receiver(post_save, sender=Product)
def log_product_save(sender, instance, created, **kwargs):
    action = 'CREATE' if created else 'UPDATE'
    # Note: tracking the 'user' here is tricky without middleware or threadlocals
    # For now, we'll log the basic action. 
    # In a real app, we'd use something like django-crum or custom middleware to get the current user.
    AuditLog.objects.create(
        model_name='Product',
        object_id=instance.id,
        object_repr=str(instance),
        action=action,
        user=instance.updated_by if not created else instance.created_by
    )

@receiver(post_delete, sender=Product)
def log_product_delete(sender, instance, **kwargs):
    AuditLog.objects.create(
        model_name='Product',
        object_id=instance.id,
        object_repr=str(instance),
        action='DELETE'
    )
