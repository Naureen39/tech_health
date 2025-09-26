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
        initial=(timezone.now().date() + timedelta(days=1)),
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'min': (timezone.now().date() + timedelta(days=1)).isoformat()
        })
    )
    appointment_time = forms.ChoiceField(
        choices=[],
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'appointment_time'
        })
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['appointment_time'].choices = self.get_time_slots()
    
    def get_time_slots(self):
        """Generate available time slots for business hours"""
        from datetime import time
        
        time_slots = []
        
        # Business hours: 8 AM to 6 PM, 30-minute intervals
        start_hour = 8
        end_hour = 18
        
        for hour in range(start_hour, end_hour):
            for minute in [0, 30]:
                slot_time = time(hour, minute)
                time_display = slot_time.strftime('%I:%M %p')
                time_slots.append((slot_time.isoformat(), time_display))
        
        return time_slots
    duration_minutes = forms.IntegerField(
        initial=30,
        min_value=15,
        max_value=240,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': '15',
            'max': '240',
            'step': '15',
            'placeholder': '30'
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
        today = timezone.now().date()
        if date and date <= today:
            raise forms.ValidationError("Appointment date must be for tomorrow or later.")
        return date

    def clean(self):
        cleaned_data = super().clean()
        provider = cleaned_data.get('provider')
        appointment_date = cleaned_data.get('appointment_date')
        appointment_time = cleaned_data.get('appointment_time')
        
        if provider and appointment_date and appointment_time:
            # Parse the selected time slot (ISO format)
            from datetime import time
            selected_time = time.fromisoformat(appointment_time)
            
            appointment_datetime = timezone.make_aware(
                datetime.combine(appointment_date, selected_time)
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
        
        # Parse the selected time slot (ISO format)
        from datetime import time
        selected_time = time.fromisoformat(self.cleaned_data['appointment_time'])
        
        appointment_datetime = timezone.make_aware(
            datetime.combine(
                self.cleaned_data['appointment_date'],
                selected_time
            )
        )
        
        appointment = Appointment(
            client=client,
            provider=self.cleaned_data['provider'],
            appointment_time=appointment_datetime,
            duration_minutes=self.cleaned_data['duration_minutes'],
            notes=self.cleaned_data['notes'],
            location=self.cleaned_data['location']
        )
        
        # Call model's clean method for additional validation
        appointment.clean()
        appointment.save()
        
        return appointment
