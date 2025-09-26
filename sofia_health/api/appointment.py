"""
Appointment API - Single Responsibility: Handle all appointment-related API operations
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from datetime import datetime, time, timedelta
from ..models.appointment import Appointment
from ..models.client import Client
from ..models.doctor import Doctor


@api_view(['POST'])
@permission_classes([AllowAny])
def book_appointment(request):
    """
    Book a new appointment.
    Single responsibility: Handle appointment booking logic
    """
    try:
        data = request.data
        
        required_fields = ['client_name', 'client_email', 'client_phone', 
                          'appointment_date', 'appointment_time', 'provider_id']
        
        for field in required_fields:
            if not data.get(field):
                return Response({
                    'success': False,
                    'message': f'Missing required field: {field}'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        client, created = Client.objects.get_or_create(
            email=data['client_email'],
            defaults={
                'name': data['client_name'],
                'phone': data['client_phone']
            }
        )
        
        if not created:
            client.name = data['client_name']
            client.phone = data['client_phone']
            client.save()
        
        try:
            doctor = Doctor.objects.get(id=data['provider_id'], is_active=True)
        except Doctor.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Invalid or inactive provider selected'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        appointment_datetime = datetime.combine(
            datetime.strptime(data['appointment_date'], '%Y-%m-%d').date(),
            datetime.strptime(data['appointment_time'], '%H:%M').time()
        )
        appointment_datetime = timezone.make_aware(appointment_datetime)
        
        now = timezone.now()
        if appointment_datetime <= now:
            return Response({
                'success': False,
                'message': 'Appointment must be in the future'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if not (8 <= appointment_datetime.hour < 18):
            return Response({
                'success': False,
                'message': 'Appointments must be during business hours (8 AM - 6 PM)'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if Appointment.objects.filter(
            provider=doctor,
            appointment_time=appointment_datetime
        ).exists():
            return Response({
                'success': False,
                'message': 'This time slot is already booked'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        appointment = Appointment.objects.create(
            client=client,
            provider=doctor,
            appointment_time=appointment_datetime,
            duration_minutes=data.get('duration_minutes', 30),
            location=data.get('location', ''),
            notes=data.get('notes', ''),
            status='scheduled'
        )
        
        return Response({
            'success': True,
            'message': 'Appointment booked successfully!',
            'data': {
                'id': appointment.id,
                'client_name': client.name,
                'doctor_name': doctor.name,
                'appointment_date': appointment_datetime.date().isoformat(),
                'appointment_time': appointment_datetime.time().isoformat(),
                'duration_minutes': appointment.duration_minutes,
                'location': appointment.location,
                'status': appointment.status
            }
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({
            'success': False,
            'message': 'An error occurred while booking the appointment'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_providers(request):
    """
    Get available providers.
    Single responsibility: Fetch provider data
    """
    try:
        providers = Doctor.objects.filter(is_active=True).values(
            'id', 'name', 'specialty', 'phone'
        )
        
        return Response({
            'success': True,
            'data': list(providers)
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'success': False,
            'message': 'Failed to fetch providers'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_time_slots(request):
    """
    Get available time slots for a provider on a specific date.
    Single responsibility: Fetch available time slots
    """
    try:
        provider_id = request.GET.get('provider_id')
        date_str = request.GET.get('date')
        
        if not provider_id or not date_str:
            return Response({
                'success': False,
                'message': 'Both provider_id and date parameters are required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        appointment_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        
        today = timezone.now().date()
        if appointment_date <= today:
            return Response({
                'success': False,
                'message': 'Date must be in the future'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            doctor = Doctor.objects.get(id=provider_id, is_active=True)
        except Doctor.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Provider not found or inactive'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Get existing appointments for the date
        start_datetime = timezone.make_aware(datetime.combine(appointment_date, time(0, 0)))
        end_datetime = timezone.make_aware(datetime.combine(appointment_date, time(23, 59)))
        
        existing_appointments = Appointment.objects.filter(
            provider_id=provider_id,
            appointment_time__range=[start_datetime, end_datetime]
        ).values_list('appointment_time', flat=True)
        
        available_slots = []
        current_time = time(8, 0)
        
        while current_time < time(18, 0):
            slot_datetime = timezone.make_aware(
                datetime.combine(appointment_date, current_time)
            )
            
            if slot_datetime not in existing_appointments:
                available_slots.append({
                    'time': current_time.strftime('%H:%M'),
                    'display': current_time.strftime('%I:%M %p')
                })
            
            current_datetime = datetime.combine(appointment_date, current_time)
            current_datetime += timedelta(minutes=30)
            current_time = current_datetime.time()
        
        return Response({
            'success': True,
            'data': {
                'date': date_str,
                'provider_id': int(provider_id),
                'available_slots': available_slots
            }
        }, status=status.HTTP_200_OK)
        
    except ValueError:
        return Response({
            'success': False,
            'message': 'Invalid date format. Use YYYY-MM-DD'
        }, status=status.HTTP_400_BAD_REQUEST)
        
    except Exception as e:
        return Response({
            'success': False,
            'message': f'Failed to fetch time slots: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
