
from django.db import transaction

from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from .models import Order
from .serializers import orderSerializer
from ebook.models import Ebook
from library.models import Library


# ---------------------------------------------------------
# 1. CREATE ORDER
# ---------------------------------------------------------

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_order(request):

    ebook_id = request.data.get('ebook')

    try:
        ebook_id = int(ebook_id)
    except (TypeError, ValueError):
        return Response(
            {"error": "Valid ebook ID is required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        with transaction.atomic():

            ebook = Ebook.objects.select_for_update().get(
                id=ebook_id,
                is_active=True
            )

            if Library.objects.filter(
                user=request.user,
                ebook=ebook
            ).exists():
                return Response(
                    {"error": "You have already purchased this ebook"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            existing_paid_order = Order.objects.filter(
                user=request.user,
                ebook=ebook,
                payment_status='Paid'
            ).exists()

            if existing_paid_order:
                return Response(
                    {"error": "You have already purchased this ebook"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            existing_order = Order.objects.filter(
                user=request.user,
                ebook=ebook,
                payment_status='Pending'
            ).first()

            if existing_order:
                serializer = orderSerializer(existing_order)

                return Response(
                    {
                        "message": "You already have a pending order",
                        "data": serializer.data
                    },
                    status=status.HTTP_200_OK
                )

            order = Order.objects.create(
                user=request.user,
                ebook=ebook,
                amount=ebook.price,
                payment_status='Pending'
            )

            serializer = orderSerializer(order)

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


# ---------------------------------------------------------
# 2. GET USER ORDERS
# ---------------------------------------------------------

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_orders(request):

    orders = Order.objects.filter(
        user=request.user
    ).select_related('ebook')

    serializer = orderSerializer(orders, many=True)

    return Response(
        serializer.data,
        status=status.HTTP_200_OK
    )


# ---------------------------------------------------------
# 3. GET ORDER DETAILS
# ---------------------------------------------------------

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_order_details(request, id):

    try:
        order = Order.objects.select_related('ebook').get(
            id=id,
            user=request.user
        )

        serializer = orderSerializer(order)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    except Order.DoesNotExist:
        return Response(
            {"error": "Order not found"},
            status=status.HTTP_404_NOT_FOUND
        )
