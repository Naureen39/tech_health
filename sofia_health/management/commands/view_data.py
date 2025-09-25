from django.core.management.base import BaseCommand
from sofia_health.models import Client, Doctor, Appointment


class Command(BaseCommand):
    help = 'View all data in the database'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('=== SOFIA HEALTH DATABASE DATA ===\n'))

        self.stdout.write(self.style.WARNING('📋 CLIENTS:'))
        clients = Client.objects.all()
        for client in clients:
            self.stdout.write(f'  • {client.name} ({client.email}) - {client.phone}')
        self.stdout.write(f'  Total: {clients.count()} clients\n')

        self.stdout.write(self.style.WARNING('👨‍⚕️ DOCTORS:'))
        doctors = Doctor.objects.all()
        for doctor in doctors:
            self.stdout.write(f'  • {doctor.name} - {doctor.specialty} (License: {doctor.license_number})')
            self.stdout.write(f'    Email: {doctor.email} | Experience: {doctor.years_experience} years')
            self.stdout.write(f'    Fee: ${doctor.consultation_fee} | Available: {", ".join(doctor.available_days)}')
            self.stdout.write('')
        self.stdout.write(f'  Total: {doctors.count()} doctors\n')

        self.stdout.write(self.style.WARNING('📅 APPOINTMENTS:'))
        appointments = Appointment.objects.all().order_by('appointment_time')
        for appointment in appointments:
            self.stdout.write(f'  • {appointment.client.name} with {appointment.provider.name}')
            self.stdout.write(f'    Time: {appointment.appointment_time.strftime("%Y-%m-%d %H:%M")}')
            self.stdout.write(f'    Duration: {appointment.duration_minutes} min | Status: {appointment.status}')
            self.stdout.write(f'    Location: {appointment.location}')
            if appointment.notes:
                self.stdout.write(f'    Notes: {appointment.notes}')
            self.stdout.write('')
        self.stdout.write(f'  Total: {appointments.count()} appointments\n')

        self.stdout.write(self.style.SUCCESS('📊 SUMMARY:'))
        self.stdout.write(f'  • {clients.count()} clients')
        self.stdout.write(f'  • {doctors.count()} doctors')
        self.stdout.write(f'  • {appointments.count()} appointments')
        
        status_counts = {}
        for appointment in appointments:
            status = appointment.status
            status_counts[status] = status_counts.get(status, 0) + 1
        
        self.stdout.write('\n  📈 Appointment Status Breakdown:')
        for status, count in status_counts.items():
            self.stdout.write(f'    • {status.title()}: {count}')
