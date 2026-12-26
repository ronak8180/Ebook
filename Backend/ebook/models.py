from django.core.validators import FileExtensionValidator
from django.db import models
from categories.models import Catogeory
from django.core.files.storage import FileSystemStorage
from django.conf import settings

class PrivateFileSystemStorage(FileSystemStorage):
    def url(self, name):
        raise ValueError("Private files do not have public URLs.")

    

private_pdf_storage = PrivateFileSystemStorage(
    location=settings.BASE_DIR / 'private_media'
)


class Ebook(models.Model):
    catogeory = models.ForeignKey(
        Catogeory,
        on_delete=models.CASCADE,
        related_name='ebooks',
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    author = models.CharField(max_length=150)

    price = models.DecimalField(max_digits=10, decimal_places=2)

    pdf_file = models.FileField(
    upload_to='ebooks/pdfs/',
    storage=private_pdf_storage,
    validators=[FileExtensionValidator(allowed_extensions=['pdf'])],
    )

 


    
    thumbnail = models.ImageField(
        upload_to='ebooks/thumbnails/',
        blank=True,
        null=True,
    )

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title