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
        
        time_str = data['appointment_time']
        if len(time_str.split(':')) == 3:
            time_format = '%H:%M:%S'
        else:
            time_format = '%H:%M'
            
        appointment_datetime = datetime.combine(
            datetime.strptime(data['appointment_date'], '%Y-%m-%d').date(),
            datetime.strptime(time_str, time_format).time()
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
        
        response_data = {
            'success': True,
            'message': 'Appointment booked successfully!',
            'data': {
                'id': appointment.id,
                'client_name': client.name,
                'client_email': client.email,
                'client_phone': client.phone,
                'doctor_name': doctor.name,
                'appointment_date': appointment_datetime.date().isoformat(),
                'appointment_time': appointment_datetime.time().isoformat(),
                'duration_minutes': appointment.duration_minutes,
                'location': appointment.location,
                'notes': appointment.notes,
                'provider_id': doctor.id,
                'status': appointment.status
            }
        }
        
        return Response(response_data, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        logger.error(f"Error booking appointment: {str(e)}")
        return Response({
            'success': False,
            'message': 'An error occurred while booking the appointment'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_providers(request):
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


