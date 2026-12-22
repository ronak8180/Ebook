from django.shortcuts import render
from .models import Catogeory
from .serializers import CatogeorySerializer
from rest_framework.response import Response
from rest_framework.decorators import api_view 
# Create your views here.


@api_view(['GET'])
def get_categories(request):
    categories = Catogeory.objects.all()
    serializer =CatogeorySerializer(categories, many=True)
    return Response(serializer.data)





