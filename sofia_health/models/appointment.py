from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from datetime import datetime, timedelta, time
from .provider import Provider
from .client import Client
from ..validators import (
    validate_future_datetime,
    validate_business_hours,
    validate_duration_range,
    validate_appointment_advance_booking,
    validate_appointment_minimum_advance
)


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('no_show', 'No Show'),
    ]

    provider = models.ForeignKey(Provider, on_delete=models.CASCADE, related_name='appointments')
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='appointments')
    
    appointment_time = models.DateTimeField(
        validators=[
            validate_future_datetime,
            validate_business_hours,
            validate_appointment_advance_booking,
            validate_appointment_minimum_advance
        ],
        help_text="Appointment must be for tomorrow or later, during business hours (8 AM - 6 PM), and booked with 1 hour to 6 months advance notice."
    )
    duration_minutes = models.PositiveIntegerField(
        default=30,
        validators=[
            MinValueValidator(15),
            MaxValueValidator(240),
            validate_duration_range
        ],
        help_text="Duration must be between 15 and 240 minutes."
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    
    notes = models.TextField(blank=True, null=True)
    meeting_link = models.URLField(blank=True, null=True)  # For virtual appointments
    location = models.CharField(max_length=200, blank=True, null=True)  # For in-person appointments
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['appointment_time']
        unique_together = ['provider', 'appointment_time']  # Prevent double booking

    def __str__(self):
        return f"Appointment: {self.client.name} with {self.provider.name} at {self.appointment_time}"

    @property
    def end_time(self):
        return self.appointment_time + timedelta(minutes=self.duration_minutes)

    @property
    def is_upcoming(self):
        return self.appointment_time > datetime.now() and self.status in ['scheduled', 'confirmed']

    @property
    def is_past(self):
        return self.appointment_time < datetime.now()

    def cancel(self):
        """Cancel the appointment"""
        self.status = 'cancelled'
        self.cancelled_at = datetime.now()
        self.save()

    def complete(self):
        """Mark appointment as completed"""
        self.status = 'completed'
        self.completed_at = datetime.now()
        self.save()

    def clean(self):
        """Custom model validation"""
        from django.core.exceptions import ValidationError
        
        # Validate appointment slot availability
        if self.provider and self.appointment_time:
            from ..validators import validate_appointment_slot
            try:
                validate_appointment_slot(
                    self.appointment_time, 
                    self.provider, 
                    self.id
                )
            except ValidationError as e:
                raise ValidationError({'appointment_time': e})
        
        # Validate appointment doesn't conflict with provider's working hours
        if self.appointment_time and self.provider:
            appointment_date = self.appointment_time.date()
            # You could add provider-specific working hours validation here
            # For now, we rely on the business_hours validator
        
        # Validate appointment end time doesn't exceed business hours
        if self.appointment_time and self.duration_minutes:
            end_time = self.appointment_time + timedelta(minutes=self.duration_minutes)
            if end_time.time() > time(18, 0):  # 6:00 PM
                raise ValidationError({
                    'duration_minutes': 'Appointment end time cannot exceed 6:00 PM.'
                })

    def can_be_cancelled(self):
        """Check if appointment can be cancelled (e.g., not in the past, not already cancelled)"""
        return (
            self.status in ['scheduled', 'confirmed'] and 
            self.appointment_time > datetime.now()
        )
