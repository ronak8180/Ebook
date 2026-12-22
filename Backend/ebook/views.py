from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from .models import Ebook
from .serializers import EbookSerializer
from rest_framework.decorators import permission_classes
from rest_framework.permissions import IsAdminUser


@api_view(['GET'])
def get_ebook(request):
    ebooks = Ebook.objects.select_related('catogeory').all()
    serializer = EbookSerializer(ebooks, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
def get_ebook_details(request, id):
    ebook = get_object_or_404(Ebook.objects.select_related('catogeory'), id=id)
    serializer = EbookSerializer(ebook, context={'request': request})
    return Response(serializer.data)


@api_view(['POST','PATCH'])
@permission_classes([IsAdminUser])
@parser_classes([MultiPartParser, FormParser])
def add_ebook(request):
    serializer = EbookSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PUT', 'PATCH'])
@permission_classes([IsAdminUser])
@parser_classes([MultiPartParser, FormParser])
def update_ebook(request, id):

    ebook = get_object_or_404(Ebook, id=id)

    serializer = EbookSerializer(
        ebook,
        data=request.data,
        partial=True
    )

    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )





@api_view(['DELETE'])
@permission_classes([IsAdminUser])
def delete_ebook(request,id):
    ebook=get_object_or_404(Ebook,id=id)

    ebook.delete()

    return Response({'message':"Ebook is Deleted"},status=status.HTTP_200_OK)