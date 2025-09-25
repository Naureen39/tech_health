from django import forms
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Client, Doctor, Appointment


class QuickAppointmentForm(forms.Form):
    """Quick appointment form for new clients"""
    client_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your full name'
        })
    )
    client_email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address'
        })
    )
    client_phone = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your phone number (optional)'
        })
    )
    
    provider = forms.ModelChoiceField(
        queryset=Doctor.objects.filter(is_active=True),
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    appointment_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    appointment_time = forms.TimeField(
        widget=forms.TimeInput(attrs={
            'class': 'form-control',
            'type': 'time'
        })
    )
    duration_minutes = forms.IntegerField(
        initial=60,
        min_value=15,
        max_value=240,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': '15',
            'max': '240',
            'step': '15'
        })
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Any additional notes...'
        })
    )
    location = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Appointment location (e.g., Room 101)'
        })
    )

    def clean_appointment_date(self):
        date = self.cleaned_data.get('appointment_date')
        if date and date < timezone.now().date():
            raise forms.ValidationError("Appointment date must be in the future.")
        return date

    def clean(self):
        cleaned_data = super().clean()
        provider = cleaned_data.get('provider')
        appointment_date = cleaned_data.get('appointment_date')
        appointment_time = cleaned_data.get('appointment_time')
        
        if provider and appointment_date and appointment_time:
            appointment_datetime = timezone.make_aware(
                datetime.combine(appointment_date, appointment_time)
            )
            
            if appointment_datetime <= timezone.now():
                raise forms.ValidationError("Appointment time must be in the future.")
            
            existing_appointment = Appointment.objects.filter(
                provider=provider,
                appointment_time=appointment_datetime
            )
            
            if existing_appointment.exists():
                raise forms.ValidationError(
                    "This doctor already has an appointment at this time. Please choose a different time."
                )
        
        return cleaned_data

    def save(self):
        client, created = Client.objects.get_or_create(
            email=self.cleaned_data['client_email'],
            defaults={
                'name': self.cleaned_data['client_name'],
                'phone': self.cleaned_data['client_phone']
            }
        )
        
        appointment_datetime = timezone.make_aware(
            datetime.combine(
                self.cleaned_data['appointment_date'],
                self.cleaned_data['appointment_time']
            )
        )
        
        appointment = Appointment.objects.create(
            client=client,
            provider=self.cleaned_data['provider'],
            appointment_time=appointment_datetime,
            duration_minutes=self.cleaned_data['duration_minutes'],
            notes=self.cleaned_data['notes'],
            location=self.cleaned_data['location']
        )
        
        return appointment
