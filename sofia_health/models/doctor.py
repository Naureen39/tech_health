from django.db import models
from .provider import Provider


class Doctor(Provider):
    specialty = models.CharField(max_length=100)
    license_number = models.CharField(max_length=50, unique=True)
    years_experience = models.PositiveIntegerField(default=0)
    
    # Doctor-specific fields
    consultation_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    available_days = models.JSONField(default=list, blank=True)  # ['monday', 'tuesday', ...]
    working_hours_start = models.TimeField(null=True, blank=True)
    working_hours_end = models.TimeField(null=True, blank=True)

    class Meta:
        ordering = ['specialty', 'name']

    def __str__(self):
        return f"Dr. {self.name} - {self.specialty}"

    @property
    def full_title(self):
        return f"Dr. {self.name}"
