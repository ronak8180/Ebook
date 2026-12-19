from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.
class User(AbstractUser):
    email=models.EmailField(unique=True)
    phone=models.CharField(max_length=15,blank=True,null=True)
    full_name=models.CharField(max_length=150)
    profile_img=models.ImageField(
        upload_to='profiles/',
        blank=True,
        null=True
    )

    def __str__(self):
        return self.username


    