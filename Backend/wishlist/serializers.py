from rest_framework import serializers
from .models import Wishlist
from ebook.serializers import EbookSerializer


class wishlistSerializer(serializers.ModelSerializer):

    ebook_details = EbookSerializer(source='ebook', read_only=True)

    class Meta:
        model = Wishlist
        fields = '__all__'
        read_only_fields = ['id', 'created_at']