from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import QuickAppointmentForm


def home(request):
    """Home page with appointment booking form"""
    if request.method == 'POST':
        form = QuickAppointmentForm(request.POST)
        if form.is_valid():
            try:
                appointment = form.save()
                messages.success(request, f'Appointment booked successfully! Your appointment ID is {appointment.id}')
                return redirect('home')
            except Exception as e:
                messages.error(request, f'Error booking appointment: {str(e)}')
    else:
        form = QuickAppointmentForm()
    
    return render(request, 'sofia_health/home.html', {'form': form})


def book_appointment(request):
    """Dedicated appointment booking page"""
    if request.method == 'POST':
        form = QuickAppointmentForm(request.POST)
        if form.is_valid():
            try:
                appointment = form.save()
                messages.success(request, f'Appointment booked successfully! Your appointment ID is {appointment.id}')
                return redirect('book-appointment')
            except Exception as e:
                messages.error(request, f'Error booking appointment: {str(e)}')
    else:
        form = QuickAppointmentForm()
    
    return render(request, 'sofia_health/book_appointment.html', {'form': form})
