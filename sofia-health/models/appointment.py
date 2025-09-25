from django.db import models
from django.core.validators import MinValueValidator
from datetime import datetime, timedelta
from .provider import Provider
from .client import Client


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
    
    appointment_time = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(
        default=60,
        validators=[MinValueValidator(15)]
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

    def can_be_cancelled(self):
        """Check if appointment can be cancelled (e.g., not in the past, not already cancelled)"""
        return (
            self.status in ['scheduled', 'confirmed'] and 
            self.appointment_time > datetime.now()
        )
