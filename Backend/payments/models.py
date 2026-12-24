from django.db import models
from orders.models import Order


class Payment(models.Model):

    PAYMENT_STATUS = [
        ('Created', 'Created'),
        ('Success', 'Success'),
        ('Failed', 'Failed'),
    ]

    # Connect payment with an order
    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        related_name='payment'
    )

    # Razorpay order ID
    razorpay_order_id = models.CharField(
        max_length=150,
        unique=True
    )

    # Razorpay payment ID
    razorpay_payment_id = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    # Payment signature for verification
    razorpay_signature = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    # Payment amount
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    # Payment status
    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default='Created'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.order.id} - {self.status}"