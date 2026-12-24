import razorpay

from decimal import Decimal
from django.conf import settings

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from orders.models import Order
from .models import Payment


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_payment(request):

    order_id = request.data.get('order_id')

    try:
        order = Order.objects.get(
            id=order_id,
            user=request.user
        )

        if order.ebook.price <= 0:
             return Response(
                {"error": "Free ebooks do not require payment"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if order.payment_status == 'Paid':
            return Response(
                {"error": "This order is already paid"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if Payment.objects.filter(order=order).exists():
            return Response(
                {"error": "Payment already created for this order"},
                status=status.HTTP_400_BAD_REQUEST
            )

        client = razorpay.Client(
            auth=(
                settings.RAZORPAY_KEY_ID,
                settings.RAZORPAY_KEY_SECRET
            )
        )

        amount = int(order.amount * 100)

        razorpay_order = client.order.create({
            "amount": amount,
            "currency": "INR",
            "receipt": f"order_{order.id}"
        })

        payment = Payment.objects.create(
            order=order,
            razorpay_order_id=razorpay_order['id'],
            amount=order.amount,
            status='Created'
        )

        return Response({
            "message": "Razorpay order created successfully",
            "key": settings.RAZORPAY_KEY_ID,
            "razorpay_order_id": payment.razorpay_order_id,
            "amount": amount,
            "currency": "INR",
            "notehub_order_id": order.id
        }, status=status.HTTP_201_CREATED)

    except Order.DoesNotExist:
        return Response(
            {"error": "Order not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    except Exception as e:
        print("Razorpay error:", str(e))
        return Response(
            {"error": "Unable to create Razorpay order"},
            status=status.HTTP_502_BAD_GATEWAY
        )





@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_payment(request):

    razorpay_order_id = request.data.get('razorpay_order_id')
    razorpay_payment_id = request.data.get('razorpay_payment_id')
    razorpay_signature = request.data.get('razorpay_signature')

    try:
        payment = Payment.objects.get(
            razorpay_order_id=razorpay_order_id,
            order__user=request.user
        )

        client = razorpay.Client(
            auth=(
                settings.RAZORPAY_KEY_ID,
                settings.RAZORPAY_KEY_SECRET
            )
        )

        client.utility.verify_payment_signature({
            'razorpay_order_id': razorpay_order_id,
            'razorpay_payment_id': razorpay_payment_id,
            'razorpay_signature': razorpay_signature
        })

        payment.razorpay_payment_id = razorpay_payment_id
        payment.razorpay_signature = razorpay_signature
        payment.status = 'Success'
        payment.save()

        payment.order.payment_status = 'Paid'
        payment.order.save()

        return Response({
            "message": "Payment verified successfully"
        }, status=status.HTTP_200_OK)

    except Payment.DoesNotExist:
        return Response(
            {"error": "Payment record not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    except razorpay.errors.SignatureVerificationError:
        return Response(
            {"error": "Invalid payment signature"},
            status=status.HTTP_400_BAD_REQUEST
        )