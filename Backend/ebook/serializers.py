from rest_framework import serializers
from .models import Ebook


class EbookSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='catogeory.name', read_only=True)

    class Meta:
        model = Ebook
        fields = '__all__'


