"""
Payment Service - Single Responsibility: Handle payment business logic
"""
from decimal import Decimal
from typing import Dict, Any, Optional, Tuple
from django.utils import timezone
from django.db import transaction
from django.conf import settings
import logging

from ..models import Payment, PaymentLog, PaymentConfiguration, Appointment
from .stripe_service import StripeService

logger = logging.getLogger(__name__)


class PaymentService:
    def __init__(self):
        self.stripe_service = StripeService()

    def create_payment_for_appointment(
        self, 
        appointment: Appointment, 
        amount: Decimal = None
    ) -> Tuple[bool, Payment, Dict[str, Any]]:
        """
        Create a payment for an appointment
        
        Args:
            appointment: Appointment instance
            amount: Payment amount (if None, uses default pricing)
            
        Returns:
            Tuple of (success, payment_instance, data)
        """
        try:
            if amount is None:
                amount = self._calculate_appointment_fee(appointment)
            
            payment = Payment.objects.create(
                appointment=appointment,
                amount=amount,
                currency=settings.PAYMENT_CURRENCY,
                status='pending'
            )
            
            self._log_payment_event(payment, 'created', 'Payment created for appointment')
            
            return True, payment, {'payment_id': payment.id, 'amount': amount}
            
        except Exception as e:
            logger.error(f"Error creating payment for appointment {appointment.id}: {str(e)}")
            return False, None, {'error': str(e)}

    def create_payment_intent(
        self, 
        payment: Payment, 
        use_checkout: bool = False
    ) -> Tuple[bool, Dict[str, Any]]:
        """
        Create a Stripe PaymentIntent or CheckoutSession for a payment
        
        Args:
            payment: Payment instance
            use_checkout: Whether to use CheckoutSession instead of PaymentIntent
            
        Returns:
            Tuple of (success, data)
        """
        try:
            metadata = {
                'payment_id': str(payment.id),
                'appointment_id': str(payment.appointment.id),
                'client_id': str(payment.appointment.client.id),
            }
            
            if use_checkout:
                success, data = self.stripe_service.create_checkout_session(
                    amount=payment.amount,
                    currency=payment.currency,
                    metadata=metadata
                )
                
                if success:
                    payment.stripe_checkout_session_id = data['id']
                    payment.client_secret = data.get('payment_intent')
                    payment.save()
                    
                    self._log_payment_event(
                        payment, 
                        'checkout_session_created', 
                        f"Checkout session created: {data['id']}"
                    )
            else:
                success, data = self.stripe_service.create_payment_intent(
                    amount=payment.amount,
                    currency=payment.currency,
                    metadata=metadata
                )
                
                if success:
                    payment.stripe_payment_intent_id = data['id']
                    payment.client_secret = data['client_secret']
                    payment.save()
                    
                    self._log_payment_event(
                        payment, 
                        'intent_created', 
                        f"PaymentIntent created: {data['id']}"
                    )
            
            return success, data
            
        except Exception as e:
            logger.error(f"Error creating payment intent for payment {payment.id}: {str(e)}")
            return False, {'error': str(e)}

    def process_payment_success(
        self, 
        payment_intent_id: str, 
        charge_id: str = None
    ) -> Tuple[bool, Payment, Dict[str, Any]]:
        """
        Process a successful payment
        
        Args:
            payment_intent_id: Stripe PaymentIntent ID
            charge_id: Stripe Charge ID
            
        Returns:
            Tuple of (success, payment_instance, data)
        """
        try:
            with transaction.atomic():
                payment = Payment.objects.get(stripe_payment_intent_id=payment_intent_id)
                
                payment.mark_as_succeeded(charge_id)
                
                self._log_payment_event(
                    payment, 
                    'payment_succeeded', 
                    f"Payment succeeded with charge: {charge_id}"
                )
                
                if payment.appointment.status == 'scheduled':
                    payment.appointment.status = 'confirmed'
                    payment.appointment.save()
                
                return True, payment, {'payment_id': payment.id, 'status': 'succeeded'}
                
        except Payment.DoesNotExist:
            logger.error(f"Payment not found for PaymentIntent: {payment_intent_id}")
            return False, None, {'error': 'Payment not found'}
        except Exception as e:
            logger.error(f"Error processing payment success: {str(e)}")
            return False, None, {'error': str(e)}

    def process_payment_failure(
        self, 
        payment_intent_id: str, 
        reason: str = None
    ) -> Tuple[bool, Payment, Dict[str, Any]]:
        """
        Process a failed payment
        
        Args:
            payment_intent_id: Stripe PaymentIntent ID
            reason: Failure reason
            
        Returns:
            Tuple of (success, payment_instance, data)
        """
        try:
            with transaction.atomic():
                payment = Payment.objects.get(stripe_payment_intent_id=payment_intent_id)
                
                payment.mark_as_failed(reason)
                
                self._log_payment_event(
                    payment, 
                    'payment_failed', 
                    f"Payment failed: {reason or 'Unknown reason'}"
                )
                
                return True, payment, {'payment_id': payment.id, 'status': 'failed'}
                
        except Payment.DoesNotExist:
            logger.error(f"Payment not found for PaymentIntent: {payment_intent_id}")
            return False, None, {'error': 'Payment not found'}
        except Exception as e:
            logger.error(f"Error processing payment failure: {str(e)}")
            return False, None, {'error': str(e)}


    def handle_webhook_event(self, event_data: Dict[str, Any]) -> Tuple[bool, Dict[str, Any]]:
        """
        Handle Stripe webhook events
        
        Args:
            event_data: Stripe webhook event data
            
        Returns:
            Tuple of (success, data)
        """
        try:
            event_type = event_data.get('type')
            
            if event_type == 'payment_intent.succeeded':
                payment_intent = event_data['data']['object']
                charge_id = payment_intent.get('charges', {}).get('data', [{}])[0].get('id')
                
                success, payment, data = self.process_payment_success(
                    payment_intent['id'], 
                    charge_id
                )
                
                return success, data
                
            elif event_type == 'payment_intent.payment_failed':
                payment_intent = event_data['data']['object']
                reason = payment_intent.get('last_payment_error', {}).get('message', 'Payment failed')
                
                success, payment, data = self.process_payment_failure(
                    payment_intent['id'], 
                    reason
                )
                
                return success, data
                
            else:
                logger.info(f"Unhandled webhook event type: {event_type}")
                return True, {'message': 'Event not handled'}
                
        except Exception as e:
            logger.error(f"Error handling webhook event: {str(e)}")
            return False, {'error': str(e)}

    def _calculate_appointment_fee(self, appointment: Appointment) -> Decimal:
        """
        Calculate appointment fee based on configuration
        
        Args:
            appointment: Appointment instance
            
        Returns:
            Calculated fee amount
        """
        config = PaymentConfiguration.get_active_config()
        
        if config:
            return config.base_consultation_fee
        
        # Default fee if no configuration
        return Decimal('100.00')

    def _log_payment_event(
        self, 
        payment: Payment, 
        event_type: str, 
        message: str, 
        stripe_data: Dict[str, Any] = None
    ):
        """
        Log a payment event
        
        Args:
            payment: Payment instance
            event_type: Event type
            message: Event message
            stripe_data: Raw Stripe data if applicable
        """
        PaymentLog.objects.create(
            payment=payment,
            event_type=event_type,
            message=message,
            stripe_data=stripe_data
        )
