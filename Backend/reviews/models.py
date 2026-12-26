from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from ebook.models import Ebook


class Review(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews'
    )

    ebook = models.ForeignKey(
        Ebook,
        on_delete=models.CASCADE,
        related_name='reviews'
    )

    rating = models.IntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5)
        ]
    )

    comment = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # It ensures that one user cannot submit multiple reviews for the same ebook.
        unique_together = ('user', 'ebook')


    def __str__(self):
        return f"{self.user.username} - {self.ebook.title}"