from rest_framework import serializers
from .models import Order
from ebook.serializers import EbookSerializer

class orderSerializer(serializers.ModelSerializer):

    ebook_details = EbookSerializer(source='ebook', read_only=True)

    class Meta:
        model=Order
        fields = [
            'id',
            'ebook',
            'ebook_details',
            'amount',
            'payment_status',
            'created_at'
        ]
       

        read_only_fields = [
            'id',
            'amount',
            'payment_status',
            'created_at'
        ]



