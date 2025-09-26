"""
API URL configuration
"""
from django.urls import path
from . import appointment, payment

urlpatterns = [
    # Appointment endpoints
    path('appointments/book/', appointment.book_appointment, name='book-appointment'),
    path('providers/', appointment.get_providers, name='get-providers'),
    
    # Payment endpoints
    path('payments/create-intent/', payment.create_payment_intent, name='api_create_payment_intent'),
    path('payments/create/', payment.create_payment, name='api_create_payment'),
    path('payments/<int:payment_id>/status/', payment.get_payment_status, name='api_get_payment_status'),
    path('payments/confirm/', payment.confirm_payment, name='api_confirm_payment'),
    path('payments/config/', payment.get_payment_config, name='api_get_payment_config'),
    path('webhooks/stripe/', payment.StripeWebhookView.as_view(), name='api_stripe_webhook'),
]
