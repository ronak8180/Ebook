from django.shortcuts import render
from rest_framework.decorators import api_view,permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from ebook.models import Ebook
from .models import Wishlist
from .serializers import wishlistSerializer
# Create your views here.

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_wishlist(request):
    ebook_id=request.data.get('ebook')
    try:
        ebook=Ebook.objects.get(id=ebook_id,is_active=True)
        wishlist , created=Wishlist.objects.get_or_create(
            user=request.user,
            ebook=ebook
        )

        if not created:
            return Response({"Message":"Ebook Already In Wishlist"},status=status.HTTP_200_OK)

        return Response({'message':'Ebook added to wishlist',
                        'data':wishlistSerializer(wishlist).data},
                        status=status.HTTP_201_CREATED)

    except Ebook.DoesNotExist:
        return Response(
            {'error':"Ebook Not Exist"},
            status=status.HTTP_404_NOT_FOUND
        )




# 2. Get user's wishlist
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_wishlist(request):

    wishlist = Wishlist.objects.filter(user=request.user).select_related('ebook')

    serializer = wishlistSerializer(wishlist, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)
    
        
# 3. Remove ebook from wishlist
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def remove_wishlist(request, id):

    try:
        wishlist = Wishlist.objects.get(
            id=id,
            user=request.user
        )

        wishlist.delete()

        return Response(
            {"message": "Ebook removed from wishlist"},
            status=status.HTTP_200_OK
        )

    except Wishlist.DoesNotExist:
        return Response(
            {"error": "Wishlist item not found"},
            status=status.HTTP_404_NOT_FOUND
        )