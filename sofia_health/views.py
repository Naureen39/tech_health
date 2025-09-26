from django.shortcuts import render
from .forms import QuickAppointmentForm


def home(request):
    form = QuickAppointmentForm()
    return render(request, 'sofia_health/home.html', {'form': form})


def book_appointment(request):
    form = QuickAppointmentForm()
    return render(request, 'sofia_health/book_appointment.html', {'form': form})


def payment(request):
    from django.conf import settings
    import time
    
    context = {
        'STRIPE_PUBLISHABLE_KEY': settings.STRIPE_PUBLISHABLE_KEY,
        'timestamp': int(time.time()),
        'DEBUG': settings.DEBUG,
    }
    return render(request, 'sofia_health/payment.html', context)


def payment_success(request):
    context = {
        'url_params': dict(request.GET.items()),
        'debug_mode': False
    }
    return render(request, 'sofia_health/payment_success.html', context)
