"""
Stripe Service - Single Responsibility: Handle all Stripe API interactions
"""
import stripe
from django.conf import settings
from django.utils import timezone
from decimal import Decimal
from typing import Dict, Any, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class StripeService:
    """
    Stripe Service - Single responsibility: Handle Stripe API operations
    """
    
    def __init__(self):
        """Initialize Stripe with API key"""
        if not settings.STRIPE_SECRET_KEY:
            raise ValueError("STRIPE_SECRET_KEY is not configured. Please set it in your environment variables.")
        
        stripe.api_key = settings.STRIPE_SECRET_KEY
        self.currency = settings.PAYMENT_CURRENCY
        self.success_url = settings.PAYMENT_SUCCESS_URL
        self.cancel_url = settings.PAYMENT_CANCEL_URL
        
        # Log configuration status
        logger.info(f"Stripe service initialized with currency: {self.currency}")
        logger.info(f"Success URL: {self.success_url}")
        logger.info(f"Cancel URL: {self.cancel_url}")

    def create_payment_intent(
        self, 
        amount: Decimal, 
        currency: str = None,
        metadata: Dict[str, str] = None,
        appointment_id: int = None
    ) -> Tuple[bool, Dict[str, Any]]:
        """
        Create a Stripe PaymentIntent
        
        Args:
            amount: Payment amount
            currency: Payment currency
            metadata: Additional metadata
            appointment_id: Appointment ID for tracking
            
        Returns:
            Tuple of (success, data)
        """
        try:
            intent_data = {
                'amount': int(amount * 100),  # Convert to cents
                'currency': currency or self.currency,
                'automatic_payment_methods': {
                    'enabled': True,
                },
            }
            
            # Add appointment_id to metadata if provided
            if appointment_id:
                if not metadata:
                    metadata = {}
                metadata['appointment_id'] = str(appointment_id)
            
            if metadata:
                intent_data['metadata'] = metadata
                
            payment_intent = stripe.PaymentIntent.create(**intent_data)
            
            logger.info(f"Created PaymentIntent: {payment_intent.id}")
            
            return True, {
                'id': payment_intent.id,
                'client_secret': payment_intent.client_secret,
                'status': payment_intent.status,
                'amount': payment_intent.amount,
                'currency': payment_intent.currency,
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating PaymentIntent: {str(e)}")
            return False, {'error': str(e)}
        except Exception as e:
            logger.error(f"Unexpected error creating PaymentIntent: {str(e)}")
            return False, {'error': str(e)}

    def create_checkout_session(
        self,
        amount: Decimal,
        currency: str = None,
        metadata: Dict[str, str] = None,
        success_url: str = None,
        cancel_url: str = None
    ) -> Tuple[bool, Dict[str, Any]]:
        """
        Create a Stripe Checkout Session
        
        Args:
            amount: Payment amount
            currency: Payment currency
            metadata: Additional metadata
            success_url: Success redirect URL
            cancel_url: Cancel redirect URL
            
        Returns:
            Tuple of (success, data)
        """
        try:
            session_data = {
                'payment_method_types': ['card'],
                'line_items': [{
                    'price_data': {
                        'currency': currency or self.currency,
                        'product_data': {
                            'name': 'Healthcare Appointment',
                            'description': 'Payment for medical consultation',
                        },
                        'unit_amount': int(amount * 100),  # Convert to cents
                    },
                    'quantity': 1,
                }],
                'mode': 'payment',
                'success_url': success_url or self.success_url,
                'cancel_url': cancel_url or self.cancel_url,
            }
            
            if metadata:
                session_data['metadata'] = metadata
                
            checkout_session = stripe.checkout.Session.create(**session_data)
            
            logger.info(f"Created CheckoutSession: {checkout_session.id}")
            
            return True, {
                'id': checkout_session.id,
                'url': checkout_session.url,
                'payment_intent': checkout_session.payment_intent,
                'status': checkout_session.status,
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating CheckoutSession: {str(e)}")
            return False, {'error': str(e)}
        except Exception as e:
            logger.error(f"Unexpected error creating CheckoutSession: {str(e)}")
            return False, {'error': str(e)}

    def retrieve_payment_intent(self, payment_intent_id: str) -> Tuple[bool, Dict[str, Any]]:
        """
        Retrieve a PaymentIntent from Stripe
        
        Args:
            payment_intent_id: Stripe PaymentIntent ID
            
        Returns:
            Tuple of (success, data)
        """
        try:
            payment_intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            
            return True, {
                'id': payment_intent.id,
                'status': payment_intent.status,
                'amount': payment_intent.amount,
                'currency': payment_intent.currency,
                'client_secret': payment_intent.client_secret,
                'charges': payment_intent.charges.data if payment_intent.charges else [],
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error retrieving PaymentIntent {payment_intent_id}: {str(e)}")
            return False, {'error': str(e)}
        except Exception as e:
            logger.error(f"Unexpected error retrieving PaymentIntent {payment_intent_id}: {str(e)}")
            return False, {'error': str(e)}

    def retrieve_checkout_session(self, session_id: str) -> Tuple[bool, Dict[str, Any]]:
        """
        Retrieve a CheckoutSession from Stripe
        
        Args:
            session_id: Stripe CheckoutSession ID
            
        Returns:
            Tuple of (success, data)
        """
        try:
            session = stripe.checkout.Session.retrieve(session_id)
            
            return True, {
                'id': session.id,
                'status': session.status,
                'payment_status': session.payment_status,
                'payment_intent': session.payment_intent,
                'amount_total': session.amount_total,
                'currency': session.currency,
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error retrieving CheckoutSession {session_id}: {str(e)}")
            return False, {'error': str(e)}
        except Exception as e:
            logger.error(f"Unexpected error retrieving CheckoutSession {session_id}: {str(e)}")
            return False, {'error': str(e)}


    def verify_webhook_signature(self, payload: bytes, signature: str) -> Tuple[bool, Dict[str, Any]]:
        """
        Verify Stripe webhook signature
        
        Args:
            payload: Raw webhook payload
            signature: Stripe signature header
            
        Returns:
            Tuple of (success, event_data)
        """
        try:
            event = stripe.Webhook.construct_event(
                payload, signature, settings.STRIPE_WEBHOOK_SECRET
            )
            
            return True, {
                'id': event.id,
                'type': event.type,
                'data': event.data,
                'created': event.created,
            }
            
        except ValueError as e:
            logger.error(f"Invalid payload: {str(e)}")
            return False, {'error': 'Invalid payload'}
        except stripe.error.SignatureVerificationError as e:
            logger.error(f"Invalid signature: {str(e)}")
            return False, {'error': 'Invalid signature'}
        except Exception as e:
            logger.error(f"Unexpected error verifying webhook: {str(e)}")
            return False, {'error': str(e)}

    def calculate_application_fee(self, amount: Decimal, fee_percentage: float = 2.9) -> Decimal:
        """
        Calculate application fee (Stripe fee + platform fee)
        
        Args:
            amount: Payment amount
            fee_percentage: Fee percentage (default 2.9% for Stripe)
            
        Returns:
            Application fee amount
        """
        # Stripe fee: 2.9% + $0.30
        stripe_fee = (amount * Decimal(str(fee_percentage / 100))) + Decimal('0.30')
        
        # Platform fee: 1% of amount
        platform_fee = amount * Decimal('0.01')
        
        return stripe_fee + platform_fee
