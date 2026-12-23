from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.decorators import api_view,permission_classes
from rest_framework.permissions import IsAuthenticated
from .models import Order
from rest_framework import status
from .serializers import orderSerializer
from ebook.models import Ebook

# Create your views here.

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_order(request):
    ebook_id=request.data.get('ebook')
    try:
        ebook=Ebook.objects.get(id=ebook_id,is_active=True)
        order = Order.objects.create(
            user=request.user,
            ebook=ebook,
            amount=ebook.price,
            payment_status='Pending'
        )

        serializer=orderSerializer(order)

        return Response(
            {
                "message": "Order created successfully",
                "data": serializer.data
            },
            status=status.HTTP_201_CREATED
        )
    
    except Ebook.DoesNotExist:
        return Response(
            {"error": "Ebook not found"},
            status=status.HTTP_404_NOT_FOUND
        )


# 2. Get User Orders
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_orders(request):

    orders = Order.objects.filter(user=request.user).select_related('ebook')

    serializer = orderSerializer(orders, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)




# 3. Get Order Details
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_order_details(request, id):

    try:
        order = Order.objects.get(id=id, user=request.user)

        serializer = orderSerializer(order)

        return Response(serializer.data, status=status.HTTP_200_OK)

    except Order.DoesNotExist:
        return Response(
            {"error": "Order not found"},
            status=status.HTTP_404_NOT_FOUND
        )