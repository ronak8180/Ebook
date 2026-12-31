from rest_framework import serializers
from .models import Library
from ebook.serializers import EbookSerializer

class LibrarySerializer(serializers.ModelSerializer):
    ebook_details=EbookSerializer(
        source='ebook',
        read_only=True
    )

    class Meta:
        model=Library
        fields=[
            'id',
            'ebook',
            'ebook_details',
            'purchased_at'
        ]

        read_only_fields=fields


