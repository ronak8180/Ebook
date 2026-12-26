from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from .models import Review
from .serializers import ReviewSerializer


# Add Review
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_review(request):

    serializer = ReviewSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save(user=request.user)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


# Get Reviews for an Ebook
@api_view(['GET'])
@permission_classes([AllowAny])
def get_reviews(request, ebook_id):

    reviews = Review.objects.filter(
        ebook_id=ebook_id
    ).select_related('user', 'ebook')

    serializer = ReviewSerializer(reviews, many=True)

    return Response(
        serializer.data,
        status=status.HTTP_200_OK
    )



@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def update_review(request, id):

    review = get_object_or_404(
        Review,
        id=id,
        user=request.user
    )

    serializer = ReviewSerializer(
        review,
        data=request.data,
        partial=True
    )

    if serializer.is_valid():
        serializer.save()

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_review(request, id):

    review = get_object_or_404(
        Review,
        id=id,
        user=request.user
    )

    review.delete()

    return Response(
        {"message": "Review deleted successfully"},
        status=status.HTTP_200_OK
    )