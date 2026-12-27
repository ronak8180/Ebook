from rest_framework import serializers
from django.db.models import Avg, Count
from .models import Ebook


class EbookSerializer(serializers.ModelSerializer):

    category_name = serializers.CharField(
        source='catogeory.name',
        read_only=True
    )

    average_rating = serializers.SerializerMethodField()
    total_reviews = serializers.SerializerMethodField()

    class Meta:
        model = Ebook
        fields = [
            'id',
            'title',
            'description',
            'author',
            'price',
            'thumbnail',
            'category_name',
            'average_rating',
            'total_reviews'
        ]

    def get_average_rating(self, obj):
        result = obj.reviews.aggregate(
            average=Avg('rating')
        )
        return round(result['average'], 1) if result['average'] else 0

    def get_total_reviews(self, obj):
        return obj.reviews.count()

'''
Understand the new code
1. SerializerMethodField() creates a custom field whose value comes from a Python method.
2. obj.reviews accesses reviews related to this ebook because your Review model uses related_name='reviews'.
3. Avg('rating') calculates the average rating.
4. count() counts the total reviews.
5. round(..., 1) keeps one decimal place.
'''


class AdminEbookSerializer(serializers.ModelSerializer):

    pdf_file = serializers.FileField(
        write_only=True,
        required=False
    )

    class Meta:
        model = Ebook
        fields = [
            'id',
            'catogeory',
            'title',
            'description',
            'author',
            'price',
            'pdf_file',
            'thumbnail',
            'is_active',
        ]
        read_only_fields = ['id']