from rest_framework import serializers
from .models import Review


class ReviewSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source='user.username',
        read_only=True
    )

    class Meta:
        model = Review
        fields = [
            'id',
            'user',
            'username',
            'ebook',
            'rating',
            'comment',
            'created_at',
            'updated_at'
        ]

        read_only_fields = [
            'id',
            'user',
            'username',
            'created_at',
            'updated_at'
        ]