from django.db import models
from django.conf import settings
from ebook.models import Ebook 

# Create your models here.
class Wishlist(models.Model):

    user=models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='wishlist'
    )

    ebook=models.ForeignKey(
        Ebook,
        on_delete=models.CASCADE,
        related_name='wishlist_by'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together=('user','ebook')


    def __str__(self):
        return f"{self.user.username} - {self.ebook.title}"

    



