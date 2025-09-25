from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import datetime, timedelta
from sofia_health.models import Client, Doctor, Appointment


class Command(BaseCommand):
    help = 'Seed the database with sample data for Sofia Health'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing data...')
            Appointment.objects.all().delete()
            Doctor.objects.all().delete()
            Client.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Existing data cleared.'))

        self.stdout.write('Seeding database with sample data...')

        clients_data = [
            {
                'name': 'John Smith',
                'email': 'john.smith@email.com',
                'phone': '+1-555-0101'
            },
            {
                'name': 'Sarah Johnson',
                'email': 'sarah.johnson@email.com',
                'phone': '+1-555-0102'
            },
            {
                'name': 'Michael Brown',
                'email': 'michael.brown@email.com',
                'phone': '+1-555-0103'
            },
            {
                'name': 'Emily Davis',
                'email': 'emily.davis@email.com',
                'phone': '+1-555-0104'
            },
            {
                'name': 'David Wilson',
                'email': 'david.wilson@email.com',
                'phone': '+1-555-0105'
            }
        ]

        clients = []
        for client_data in clients_data:
            client, created = Client.objects.get_or_create(
                email=client_data['email'],
                defaults=client_data
            )
            clients.append(client)
            if created:
                self.stdout.write(f'Created client: {client.name}')

        doctors_data = [
            {
                'name': 'Dr. Alice Johnson',
                'email': 'alice.johnson@sofiahealth.com',
                'phone': '+1-555-0201',
                'specialty': 'Cardiology',
                'license_number': 'MD123456',
                'years_experience': 15,
                'consultation_fee': 250.00,
                'available_days': ['monday', 'tuesday', 'wednesday', 'thursday', 'friday'],
                'working_hours_start': '09:00',
                'working_hours_end': '17:00'
            },
            {
                'name': 'Dr. Robert Chen',
                'email': 'robert.chen@sofiahealth.com',
                'phone': '+1-555-0202',
                'specialty': 'Dermatology',
                'license_number': 'MD123457',
                'years_experience': 12,
                'consultation_fee': 200.00,
                'available_days': ['monday', 'wednesday', 'friday'],
                'working_hours_start': '10:00',
                'working_hours_end': '16:00'
            },
            {
                'name': 'Dr. Maria Rodriguez',
                'email': 'maria.rodriguez@sofiahealth.com',
                'phone': '+1-555-0203',
                'specialty': 'Pediatrics',
                'license_number': 'MD123458',
                'years_experience': 8,
                'consultation_fee': 180.00,
                'available_days': ['tuesday', 'thursday', 'saturday'],
                'working_hours_start': '08:00',
                'working_hours_end': '15:00'
            },
            {
                'name': 'Dr. James Wilson',
                'email': 'james.wilson@sofiahealth.com',
                'phone': '+1-555-0204',
                'specialty': 'Orthopedics',
                'license_number': 'MD123459',
                'years_experience': 20,
                'consultation_fee': 300.00,
                'available_days': ['monday', 'tuesday', 'thursday', 'friday'],
                'working_hours_start': '08:30',
                'working_hours_end': '17:30'
            },
            {
                'name': 'Dr. Lisa Anderson',
                'email': 'lisa.anderson@sofiahealth.com',
                'phone': '+1-555-0205',
                'specialty': 'Neurology',
                'license_number': 'MD123460',
                'years_experience': 18,
                'consultation_fee': 280.00,
                'available_days': ['monday', 'wednesday', 'friday'],
                'working_hours_start': '09:30',
                'working_hours_end': '16:30'
            }
        ]

        doctors = []
        for doctor_data in doctors_data:
            doctor, created = Doctor.objects.get_or_create(
                email=doctor_data['email'],
                defaults=doctor_data
            )
            doctors.append(doctor)
            if created:
                self.stdout.write(f'Created doctor: {doctor.name} - {doctor.specialty}')

        now = timezone.now()
        appointments_data = [
            {
                'client': clients[0],
                'provider': doctors[0],
                'appointment_time': now + timedelta(days=1, hours=10),
                'duration_minutes': 60,
                'status': 'scheduled',
                'notes': 'Regular checkup and consultation',
                'location': 'Room 101, Sofia Health Clinic'
            },
            {
                'client': clients[1],
                'provider': doctors[1],
                'appointment_time': now + timedelta(days=2, hours=14),
                'duration_minutes': 45,
                'status': 'confirmed',
                'notes': 'Skin condition follow-up',
                'location': 'Room 102, Sofia Health Clinic'
            },
            {
                'client': clients[2],
                'provider': doctors[2],
                'appointment_time': now + timedelta(days=3, hours=9),
                'duration_minutes': 30,
                'status': 'scheduled',
                'notes': 'Child vaccination appointment',
                'location': 'Room 103, Sofia Health Clinic'
            },
            {
                'client': clients[3],
                'provider': doctors[3],
                'appointment_time': now + timedelta(days=4, hours=11),
                'duration_minutes': 90,
                'status': 'scheduled',
                'notes': 'Knee injury consultation',
                'location': 'Room 104, Sofia Health Clinic'
            },
            {
                'client': clients[4],
                'provider': doctors[4],
                'appointment_time': now + timedelta(days=5, hours=15),
                'duration_minutes': 60,
                'status': 'confirmed',
                'notes': 'Neurological examination',
                'location': 'Room 105, Sofia Health Clinic'
            },
            {
                'client': clients[0],
                'provider': doctors[1],
                'appointment_time': now + timedelta(days=7, hours=10),
                'duration_minutes': 45,
                'status': 'scheduled',
                'notes': 'Dermatology consultation',
                'location': 'Room 102, Sofia Health Clinic'
            },
            {
                'client': clients[2],
                'provider': doctors[0],
                'appointment_time': now + timedelta(days=8, hours=14),
                'duration_minutes': 60,
                'status': 'scheduled',
                'notes': 'Cardiology checkup',
                'location': 'Room 101, Sofia Health Clinic'
            }
        ]

        for appointment_data in appointments_data:
            appointment, created = Appointment.objects.get_or_create(
                provider=appointment_data['provider'],
                appointment_time=appointment_data['appointment_time'],
                defaults=appointment_data
            )
            if created:
                self.stdout.write(f'Created appointment: {appointment.client.name} with {appointment.provider.name}')

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully seeded database with:\n'
                f'- {len(clients)} clients\n'
                f'- {len(doctors)} doctors\n'
                f'- {len(appointments_data)} appointments'
            )
        )
