from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Review, Product


@receiver([post_save, post_delete], sender=Review)
def update_product_rating(sender, instance, **kwargs):
    product = instance.product
    reviews = product.reviews.all()
    if reviews.exists():
        product.rating = sum(r.rate for r in reviews) / reviews.count()
    else:
        product.rating = 0
    product.save()
