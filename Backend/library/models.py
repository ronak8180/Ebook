from django.db import models
from django.conf import settings
from ebook.models import Ebook
from orders.models import Order
# Create your models here.

class Library(models.Model):
    user=models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='library'
    )

    ebook=models.ForeignKey(
        Ebook,
        on_delete=models.CASCADE,
        related_name='library_users',

    )

    order=models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='library_items'
    )

    purchased_at=models.DateTimeField(auto_now_add=True)


    class Meta:
        unique_together=('user','ebook')


    def __str__(self):
        return f"{self.user.username} - {self.ebook.title}"


    