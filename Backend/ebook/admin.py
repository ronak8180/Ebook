from django.contrib import admin
from .models import Ebook


@admin.register(Ebook)
class EbookAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'catogeory', 'author', 'price', 'is_active', 'created_at')
    list_filter = ('catogeory', 'is_active', 'created_at')
    search_fields = ('title', 'author', 'description')