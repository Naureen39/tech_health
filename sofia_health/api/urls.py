"""
API URL configuration
"""
from django.urls import path
from . import appointment

urlpatterns = [
    path('appointments/book/', appointment.book_appointment, name='book-appointment'),
    path('providers/', appointment.get_providers, name='get-providers'),
    path('time-slots/', appointment.get_time_slots, name='get-time-slots'),
]
