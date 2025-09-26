"""
Payment Models - Single Responsibility: Handle payment-related data
"""
from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from decimal import Decimal
from .appointment import Appointment


class Payment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('succeeded', 'Succeeded'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]

    PAYMENT_METHOD_CHOICES = [
        ('card', 'Credit Card'),
        ('bank_transfer', 'Bank Transfer'),
        ('wallet', 'Digital Wallet'),
    ]

    appointment = models.OneToOneField(
        Appointment, 
        on_delete=models.CASCADE, 
        related_name='payment',
        help_text="The appointment this payment is for"
    )
    
    amount = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        help_text="Payment amount in the specified currency"
    )
    
    currency = models.CharField(
        max_length=3, 
        default='usd',
        help_text="Payment currency (ISO 4217 code)"
    )
    
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='pending',
        help_text="Current payment status"
    )
    
    payment_method = models.CharField(
        max_length=20, 
        choices=PAYMENT_METHOD_CHOICES,
        default='card',
        help_text="Method used for payment"
    )

    stripe_payment_intent_id = models.CharField(
        max_length=255, 
        blank=True, 
        null=True,
        unique=True,
        help_text="Stripe PaymentIntent ID"
    )
    
    stripe_checkout_session_id = models.CharField(
        max_length=255, 
        blank=True, 
        null=True,
        unique=True,
        help_text="Stripe Checkout Session ID"
    )
    
    stripe_charge_id = models.CharField(
        max_length=255, 
        blank=True, 
        null=True,
        help_text="Stripe Charge ID"
    )

    # Metadata and tracking
    client_secret = models.CharField(
        max_length=255, 
        blank=True, 
        null=True,
        help_text="Client secret for frontend payment confirmation"
    )
    
    failure_reason = models.TextField(
        blank=True, 
        null=True,
        help_text="Reason for payment failure if applicable"
    )
    

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    paid_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['stripe_payment_intent_id']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"Payment {self.id} - {self.appointment.client.name} - ${self.amount}"

    @property
    def is_paid(self):
        """Check if payment is successfully completed"""
        return self.status == 'succeeded'

    @property
    def is_pending(self):
        """Check if payment is pending"""
        return self.status in ['pending', 'processing']

    @property
    def is_failed(self):
        """Check if payment has failed"""
        return self.status in ['failed', 'cancelled']


    def mark_as_succeeded(self, stripe_charge_id=None):
        """Mark payment as succeeded"""
        self.status = 'succeeded'
        self.paid_at = timezone.now()
        if stripe_charge_id:
            self.stripe_charge_id = stripe_charge_id
        self.save()

    def mark_as_failed(self, reason=None):
        """Mark payment as failed"""
        self.status = 'failed'
        if reason:
            self.failure_reason = reason
        self.save()



class PaymentLog(models.Model):
    """
    Payment Log model - Single responsibility: Track payment events and changes
    """
    EVENT_CHOICES = [
        ('created', 'Payment Created'),
        ('intent_created', 'Payment Intent Created'),
        ('checkout_session_created', 'Checkout Session Created'),
        ('payment_succeeded', 'Payment Succeeded'),
        ('payment_failed', 'Payment Failed'),
        ('status_changed', 'Status Changed'),
    ]

    payment = models.ForeignKey(
        Payment, 
        on_delete=models.CASCADE, 
        related_name='logs'
    )
    
    event_type = models.CharField(
        max_length=30, 
        choices=EVENT_CHOICES
    )
    
    message = models.TextField()
    
    stripe_data = models.JSONField(
        blank=True, 
        null=True,
        help_text="Raw Stripe webhook data if applicable"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['payment', 'event_type']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.payment} - {self.event_type} - {self.created_at}"


class PaymentConfiguration(models.Model):
    """
    Payment Configuration model - Single responsibility: Store payment settings
    """
    name = models.CharField(max_length=100, unique=True)
    is_active = models.BooleanField(default=True)
    
    base_consultation_fee = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        help_text="Base consultation fee"
    )
    
    currency = models.CharField(max_length=3, default='usd')
    
    stripe_publishable_key = models.CharField(max_length=255, blank=True)
    stripe_secret_key = models.CharField(max_length=255, blank=True)
    
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_active', 'name']

    def __str__(self):
        return f"{self.name} - ${self.base_consultation_fee}"

    @classmethod
    def get_active_config(cls):
        """Get the active payment configuration"""
        return cls.objects.filter(is_active=True).first()
