from django.db import models
from ..validators import validate_phone_number, validate_email_domain


class Client(models.Model):
    email = models.EmailField(
        unique=True,
        validators=[validate_email_domain],
        help_text="Please use a permanent email address."
    )
    name = models.CharField(max_length=100)
    phone = models.CharField(
        max_length=20, 
        blank=True, 
        null=True,
        validators=[validate_phone_number],
        help_text="Enter a valid phone number (e.g., +1 (555) 123-4567)."
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.email})"
