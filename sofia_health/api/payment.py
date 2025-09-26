"""
Payment API - Single Responsibility: Handle payment-related API operations
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.http import JsonResponse
from django.views import View
from decimal import Decimal
import json
import logging
import time

from ..models import Payment, Appointment
from ..services.payment_service import PaymentService
from ..services.stripe_service import StripeService
from django.conf import settings

logger = logging.getLogger(__name__)


@api_view(['POST'])
@permission_classes([AllowAny])
def create_payment_intent(request):
    try:
        data = request.data
        
        appointment_id = data.get('appointment_id')
        amount = data.get('amount', 5000)
        currency = data.get('currency', 'usd')
        
        if not appointment_id:
            return Response({
                'success': False,
                'message': 'Appointment ID is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            appointment = Appointment.objects.get(id=appointment_id)
        except Appointment.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Appointment not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        stripe_service = StripeService()
        success, result = stripe_service.create_payment_intent(
            amount=amount,
            currency=currency,
            appointment_id=appointment_id
        )
        
        if success:
            return Response({
                'success': True,
                'data': {
                    'client_secret': result['client_secret'],
                    'payment_intent_id': result['id'],
                    'amount': amount,
                    'currency': currency
                }
            }, status=status.HTTP_201_CREATED)
        else:
            logger.warning(f"Stripe payment intent creation failed: {result.get('error', 'Unknown error')}")
            
            try:
                import stripe
                from decimal import Decimal
                
                stripe.api_key = settings.STRIPE_SECRET_KEY
                
                test_intent = stripe.PaymentIntent.create(
                    amount=int(amount),
                    currency=currency,
                    metadata={'appointment_id': str(appointment_id)},
                    automatic_payment_methods={'enabled': True}
                )
                
                logger.info(f"Created test PaymentIntent: {test_intent.id}")
                
                return Response({
                    'success': True,
                    'data': {
                        'client_secret': test_intent.client_secret,
                        'payment_intent_id': test_intent.id,
                        'amount': amount,
                        'currency': currency
                    }
                }, status=status.HTTP_201_CREATED)
                
            except Exception as stripe_error:
                logger.error(f"Direct Stripe test payment intent creation failed: {str(stripe_error)}")
                mock_id = f'pi_demo_{appointment_id}_{int(time.time())}'
                return Response({
                    'success': True,
                    'data': {
                        'client_secret': 'demo_mode',
                        'payment_intent_id': mock_id,
                        'amount': amount,
                        'currency': currency,
                        'demo_mode': True
                    }
                }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        logger.error(f"Error creating payment intent: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to create payment intent',
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
def create_payment(request):
    """
    Create a payment for an appointment.
    Single responsibility: Handle payment creation
    """
    try:
        data = request.data
        
        appointment_id = data.get('appointment_id')
        amount = data.get('amount')
        use_checkout = data.get('use_checkout', False)
        
        if not appointment_id:
            return Response({
                'success': False,
                'message': 'Appointment ID is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            appointment = Appointment.objects.get(id=appointment_id)
        except Appointment.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Appointment not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        if hasattr(appointment, 'payment'):
            return Response({
                'success': False,
                'message': 'Payment already exists for this appointment'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if amount:
            try:
                amount = Decimal(str(amount))
            except (ValueError, TypeError):
                return Response({
                    'success': False,
                    'message': 'Invalid amount format'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        payment_service = PaymentService()
        success, payment, payment_data = payment_service.create_payment_for_appointment(
            appointment, amount
        )
        
        if not success:
            return Response({
                'success': False,
                'message': payment_data.get('error', 'Failed to create payment')
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        success, stripe_data = payment_service.create_payment_intent(
            payment, use_checkout
        )
        
        if not success:
            return Response({
                'success': False,
                'message': stripe_data.get('error', 'Failed to create payment intent')
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        return Response({
            'success': True,
            'data': {
                'payment_id': payment.id,
                'amount': float(payment.amount),
                'currency': payment.currency,
                'status': payment.status,
                'client_secret': payment.client_secret,
                'stripe_data': stripe_data
            }
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        logger.error(f"Error creating payment: {str(e)}")
        return Response({
            'success': False,
            'message': 'An error occurred while creating payment'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_payment_status(request, payment_id):
    """
    Get payment status.
    Single responsibility: Fetch payment status
    """
    try:
        payment = Payment.objects.get(id=payment_id)
        
        return Response({
            'success': True,
            'data': {
                'payment_id': payment.id,
                'amount': float(payment.amount),
                'currency': payment.currency,
                'status': payment.status,
                'appointment_id': payment.appointment.id,
                'client_name': payment.appointment.client.name,
                'created_at': payment.created_at.isoformat(),
                'paid_at': payment.paid_at.isoformat() if payment.paid_at else None,
            }
        }, status=status.HTTP_200_OK)
        
    except Payment.DoesNotExist:
        return Response({
            'success': False,
            'message': 'Payment not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"Error getting payment status: {str(e)}")
        return Response({
            'success': False,
            'message': 'An error occurred while fetching payment status'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
def confirm_payment(request):
    """
    Confirm a payment (for PaymentIntent flow).
    Single responsibility: Handle payment confirmation
    """
    try:
        data = request.data
        
        payment_intent_id = data.get('payment_intent_id')
        if not payment_intent_id:
            return Response({
                'success': False,
                'message': 'Payment intent ID is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        stripe_service = StripeService()
        success, stripe_data = stripe_service.retrieve_payment_intent(payment_intent_id)
        
        if not success:
            return Response({
                'success': False,
                'message': stripe_data.get('error', 'Failed to retrieve payment intent')
            }, status=status.HTTP_400_BAD_REQUEST)
        
        payment_service = PaymentService()
        
        if stripe_data['status'] == 'succeeded':
            charge_id = stripe_data.get('charges', [{}])[0].get('id') if stripe_data.get('charges') else None
            success, payment, data = payment_service.process_payment_success(
                payment_intent_id, charge_id
            )
        else:
            success, payment, data = payment_service.process_payment_failure(
                payment_intent_id, 'Payment not completed'
            )
        
        if not success:
            return Response({
                'success': False,
                'message': data.get('error', 'Failed to process payment')
            }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response({
            'success': True,
            'data': {
                'payment_id': payment.id,
                'status': payment.status,
                'amount': float(payment.amount),
                'currency': payment.currency,
            }
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error confirming payment: {str(e)}")
        return Response({
            'success': False,
            'message': 'An error occurred while confirming payment'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




@method_decorator(csrf_exempt, name='dispatch')
class StripeWebhookView(View):
    """
    Stripe Webhook Handler.
    Single responsibility: Handle Stripe webhook events
    """
    
    def post(self, request):
        try:
            payload = request.body
            sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
            
            if not sig_header:
                return JsonResponse({'error': 'Missing signature'}, status=400)
            
            stripe_service = StripeService()
            success, event_data = stripe_service.verify_webhook_signature(
                payload, sig_header
            )
            
            if not success:
                return JsonResponse({'error': event_data.get('error')}, status=400)
            
            payment_service = PaymentService()
            success, data = payment_service.handle_webhook_event(event_data)
            
            if success:
                return JsonResponse({'status': 'success'})
            else:
                return JsonResponse({'error': data.get('error')}, status=400)
                
        except Exception as e:
            logger.error(f"Error handling webhook: {str(e)}")
            return JsonResponse({'error': 'Internal server error'}, status=500)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_payment_config(request):
    """
    Get payment configuration.
    Single responsibility: Fetch payment configuration
    """
    try:
        from ..models import PaymentConfiguration
        
        config = PaymentConfiguration.get_active_config()
        
        if not config:
            return Response({
                'success': False,
                'message': 'No payment configuration found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        return Response({
            'success': True,
            'data': {
                'base_fee': float(config.base_consultation_fee),
                'currency': config.currency,
                'stripe_publishable_key': config.stripe_publishable_key,
            }
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting payment config: {str(e)}")
        return Response({
            'success': False,
            'message': 'An error occurred while fetching payment configuration'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
