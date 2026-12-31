
import razorpay

from django.conf import settings
from django.db import transaction

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from orders.models import Order
from .models import Payment
from library.models import Library

import hashlib
import hmac
import json

from rest_framework.permissions import AllowAny


# ---------------------------------------------------------
# CREATE PAYMENT
# ---------------------------------------------------------

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_payment(request):

    order_id = request.data.get('order_id')

    try:
        order_id = int(order_id)
    except (TypeError, ValueError):
        return Response(
            {"error": "Valid order ID is required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        with transaction.atomic():

            order = Order.objects.select_for_update().get(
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

            existing_payment = Payment.objects.filter(
                order=order
            ).first()

            if existing_payment and existing_payment.status == 'Success':
                return Response(
                    {"error": "Payment already completed"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if existing_payment and existing_payment.status == 'Created':
                return Response({
                    "message": "Payment already created",
                    "key": settings.RAZORPAY_KEY_ID,
                    "razorpay_order_id": existing_payment.razorpay_order_id,
                    "amount": int(existing_payment.amount * 100),
                    "currency": "INR",
                    "notehub_order_id": order.id
                }, status=status.HTTP_200_OK)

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

            if existing_payment:

                existing_payment.razorpay_order_id = razorpay_order['id']
                existing_payment.razorpay_payment_id = None
                existing_payment.razorpay_signature = None
                existing_payment.amount = order.amount
                existing_payment.status = 'Created'
                existing_payment.save()

                payment = existing_payment

            else:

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

    except razorpay.errors.RazorpayError:
        return Response(
            {"error": "Unable to create Razorpay order"},
            status=status.HTTP_502_BAD_GATEWAY
        )


# ---------------------------------------------------------
# VERIFY PAYMENT
# ---------------------------------------------------------

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_payment(request):

    razorpay_order_id = request.data.get('razorpay_order_id')
    razorpay_payment_id = request.data.get('razorpay_payment_id')
    razorpay_signature = request.data.get('razorpay_signature')

    if not all([
        razorpay_order_id,
        razorpay_payment_id,
        razorpay_signature
    ]):
        return Response(
            {"error": "All payment fields are required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        with transaction.atomic():

            payment = Payment.objects.select_for_update().get(
                razorpay_order_id=razorpay_order_id,
                order__user=request.user
            )

            if payment.status == 'Success':
                return Response(
                    {"message": "Payment already verified"},
                    status=status.HTTP_200_OK
                )

            order = Order.objects.select_for_update().get(
                id=payment.order_id
            )

            if order.payment_status == 'Paid':
                return Response(
                    {"error": "Order is already paid"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            client = razorpay.Client(
                auth=(
                    settings.RAZORPAY_KEY_ID,
                    settings.RAZORPAY_KEY_SECRET
                )
            )

            # Verify payment signature
            client.utility.verify_payment_signature({
                'razorpay_order_id': razorpay_order_id,
                'razorpay_payment_id': razorpay_payment_id,
                'razorpay_signature': razorpay_signature
            })

            # Fetch payment details directly from Razorpay
            razorpay_payment = client.payment.fetch(
                razorpay_payment_id
            )

            if razorpay_payment['order_id'] != razorpay_order_id:
                return Response(
                    {"error": "Payment does not belong to this order"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if razorpay_payment['status'] != 'captured':
                return Response(
                    {"error": "Payment has not been captured yet"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if razorpay_payment['amount'] != int(payment.amount * 100):
                return Response(
                    {"error": "Payment amount mismatch"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Update payment
            payment.razorpay_payment_id = razorpay_payment_id
            payment.razorpay_signature = razorpay_signature
            payment.status = 'Success'
            payment.save()

            # Update order
            order.payment_status = 'Paid'
            order.save()

            # Give ebook access
            Library.objects.get_or_create(
                user=order.user,
                ebook=order.ebook,
                defaults={'order': order}
            )

        return Response(
            {"message": "Payment verified successfully"},
            status=status.HTTP_200_OK
        )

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

    except razorpay.errors.RazorpayError:
        return Response(
            {"error": "Unable to verify payment with Razorpay"},
            status=status.HTTP_502_BAD_GATEWAY
        )


# ---------------------------------------------------------
# FAILED PAYMENT
# ---------------------------------------------------------
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def fail_payment(request):

    razorpay_order_id = request.data.get('razorpay_order_id')
    razorpay_payment_id = request.data.get('razorpay_payment_id')

    if not razorpay_order_id or not razorpay_payment_id:
        return Response(
            {"error": "Razorpay order ID and payment ID are required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        with transaction.atomic():

            payment = Payment.objects.select_for_update().get(
                razorpay_order_id=razorpay_order_id,
                order__user=request.user
            )

            if payment.status == 'Success':
                return Response(
                    {"error": "Payment is already successful"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            client = razorpay.Client(
                auth=(
                    settings.RAZORPAY_KEY_ID,
                    settings.RAZORPAY_KEY_SECRET
                )
            )

            razorpay_payment = client.payment.fetch(
                razorpay_payment_id
            )

            if razorpay_payment['order_id'] != payment.razorpay_order_id:
                return Response(
                    {"error": "Payment does not belong to this order"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if razorpay_payment['amount'] != int(payment.amount * 100):
                return Response(
                    {"error": "Payment amount mismatch"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if razorpay_payment['status'] != 'failed':
                return Response(
                    {"error": "Razorpay has not confirmed payment failure"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            payment.razorpay_payment_id = razorpay_payment_id
            payment.status = 'Failed'
            payment.save()

        return Response(
            {"message": "Payment failure recorded successfully"},
            status=status.HTTP_200_OK
        )

    except Payment.DoesNotExist:
        return Response(
            {"error": "Payment record not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    except razorpay.errors.RazorpayError:
        return Response(
            {"error": "Unable to verify payment status with Razorpay"},
            status=status.HTTP_502_BAD_GATEWAY
        )



# ---------------------------------------------------------
# RAZORPAY WEBHOOK
# ---------------------------------------------------------

@api_view(['POST'])
@permission_classes([AllowAny])
def razorpay_webhook(request):

    webhook_secret = settings.RAZORPAY_WEBHOOK_SECRET

    if not webhook_secret:
        return Response(
            {"error": "Webhook secret not configured"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    signature = request.headers.get('X-Razorpay-Signature')

    if not signature:
        return Response(
            {"error": "Webhook signature missing"},
            status=status.HTTP_400_BAD_REQUEST
        )

    expected_signature = hmac.new(
        webhook_secret.encode('utf-8'),
        request.body,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(expected_signature, signature):
        return Response(
            {"error": "Invalid webhook signature"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        payload = json.loads(request.body)

        event = payload.get('event')

        if event not in ['payment.captured', 'payment.failed']:
            return Response(
                {"message": "Event ignored"},
                status=status.HTTP_200_OK
            )

        payment_entity = (
            payload.get('payload', {})
            .get('payment', {})
            .get('entity', {})
        )

        razorpay_order_id = payment_entity.get('order_id')
        razorpay_payment_id = payment_entity.get('id')
        razorpay_amount = payment_entity.get('amount')

        if not razorpay_order_id or not razorpay_payment_id:
            return Response(
                {"error": "Invalid payment data"},
                status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():

            payment = Payment.objects.select_for_update().filter(
                razorpay_order_id=razorpay_order_id
            ).first()

            if not payment:
                return Response(
                    {"message": "Payment record not found"},
                    status=status.HTTP_200_OK
                )

            if payment.status == 'Success':
                return Response(
                    {"message": "Payment already processed"},
                    status=status.HTTP_200_OK
                )

            if razorpay_amount != int(payment.amount * 100):
                return Response(
                    {"error": "Payment amount mismatch"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            order = payment.order

            if event == 'payment.captured':

                payment.razorpay_payment_id = razorpay_payment_id
                payment.status = 'Success'
                payment.save()

                order.payment_status = 'Paid'
                order.save()

                Library.objects.get_or_create(
                    user=order.user,
                    ebook=order.ebook,
                    defaults={'order': order}
                )

            elif event == 'payment.failed':

                payment.razorpay_payment_id = razorpay_payment_id
                payment.status = 'Failed'
                payment.save()

        return Response(
            {"message": "Webhook processed successfully"},
            status=status.HTTP_200_OK
        )

    except (ValueError, TypeError, KeyError):
        return Response(
            {"error": "Invalid webhook payload"},
            status=status.HTTP_400_BAD_REQUEST
        )