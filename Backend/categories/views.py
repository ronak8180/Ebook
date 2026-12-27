
from django.shortcuts import render
from .models import Catogeory
from .serializers import CatogeorySerializer
from rest_framework.response import Response
from rest_framework.decorators import api_view 
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
# Create your views here.


@api_view(['GET'])
def get_categories(request):
    categories = Catogeory.objects.all()
    serializer =CatogeorySerializer(categories, many=True)
    return Response(serializer.data)




@api_view(['GET'])
def get_category_detail(request, id):

    category = get_object_or_404(Catogeory, id=id)

    serializer = CatogeorySerializer(category)

    return Response(serializer.data, status=status.HTTP_200_OK)