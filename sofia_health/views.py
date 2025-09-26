from django.shortcuts import render
from .forms import QuickAppointmentForm


def home(request):
    """Home page with appointment booking form"""
    form = QuickAppointmentForm()
    return render(request, 'sofia_health/home.html', {'form': form})


def book_appointment(request):
    """Dedicated appointment booking page"""
    form = QuickAppointmentForm()
    return render(request, 'sofia_health/book_appointment.html', {'form': form})
