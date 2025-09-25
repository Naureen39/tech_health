"""
Custom validators for Sofia Health application.
These validators are generic and can be reused across different models.
"""

from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import datetime, time


def validate_future_datetime(value):
    """
    Validates that the datetime is in the future (tomorrow or later).
    Generic validator that can be used for any datetime field.
    """
    if value:
        # Check if the date is today or in the past
        today = timezone.now().date()
        appointment_date = value.date()
        
        if appointment_date <= today:
            raise ValidationError(
                'Appointments can only be booked for tomorrow and onwards.',
                code='past_datetime'
            )


def validate_business_hours(value):
    """
    Validates that the time falls within business hours (8 AM to 6 PM).
    Generic validator for time fields.
    """
    if value:
        if hasattr(value, 'time'):
            time_value = value.time()
        else:
            time_value = value
            
        business_start = time(8, 0)
        business_end = time(18, 0)
        
        if not (business_start <= time_value < business_end):
            raise ValidationError(
                'Appointments are only available between 8:00 AM and 6:00 PM.',
                code='outside_business_hours'
            )


def validate_duration_range(value):
    """
    Validates that duration is within acceptable range (15-240 minutes).
    Generic validator for duration fields.
    """
    if value and (value < 15 or value > 240):
        raise ValidationError(
            'Duration must be between 15 and 240 minutes.',
            code='invalid_duration'
        )


def validate_appointment_slot(value, provider=None, appointment_id=None):
    """
    Validates that the appointment slot is not already booked.
    Generic validator for appointment scheduling.
    
    Args:
        value: The appointment datetime
        provider: The provider for the appointment
        appointment_id: The current appointment ID (for updates)
    """
    if not value or not provider:
        return
        
    from .models.appointment import Appointment
    
    existing_appointments = Appointment.objects.filter(
        provider=provider,
        appointment_time=value
    )
    
    if appointment_id:
        existing_appointments = existing_appointments.exclude(id=appointment_id)
    
    if existing_appointments.exists():
        raise ValidationError(
            'This time slot is already booked. Please choose a different time.',
            code='slot_unavailable'
        )


def validate_phone_number(value):
    """
    Validates phone number format.
    Generic validator for phone number fields.
    """
    if not value:
        return
        
    import re
    cleaned_phone = re.sub(r'[^\d+]', '', value)
    
    phone_pattern = r'^[\+]?[1-9][\d]{0,15}$'
    
    if not re.match(phone_pattern, cleaned_phone):
        raise ValidationError(
            'Please enter a valid phone number.',
            code='invalid_phone'
        )


def validate_email_domain(value):
    """
    Validates email domain is not from a disposable email service.
    Generic validator for email fields.
    """
    if not value:
        return
        
    disposable_domains = [
        '10minutemail.com', 'tempmail.org', 'guerrillamail.com',
        'mailinator.com', 'throwaway.email', 'temp-mail.org'
    ]
    
    domain = value.split('@')[-1].lower()
    
    if domain in disposable_domains:
        raise ValidationError(
            'Please use a permanent email address.',
            code='disposable_email'
        )


def validate_appointment_advance_booking(value):
    """
    Validates that appointments are not booked too far in advance (max 6 months).
    Generic validator for appointment scheduling.
    """
    if not value:
        return
        
    max_advance = timezone.now() + timezone.timedelta(days=180)
    
    if value > max_advance:
        raise ValidationError(
            'Appointments cannot be booked more than 6 months in advance.',
            code='too_far_advance'
        )


def validate_appointment_minimum_advance(value):
    """
    Validates that appointments are booked with minimum advance notice (1 hour).
    Generic validator for appointment scheduling.
    """
    if not value:
        return
        
    min_advance = timezone.now() + timezone.timedelta(hours=1)
    
    if value < min_advance:
        raise ValidationError(
            'Appointments must be booked at least 1 hour in advance.',
            code='insufficient_advance'
        )
