from django.core.management.base import BaseCommand
from blood_app.models import Hospital


KARNATAKA_HOSPITALS = [
    {'name': 'Sahyadri Narayana Multispeciality Hospital', 'city': 'Shivamogga', 'address': 'Shivamogga', 'contact_number': '08182200001', 'email': 'sahyadri@shivamogga.example', 'hospital_type': 'Super Speciality'},
    {'name': 'Sarji Super Speciality Hospital', 'city': 'Shivamogga', 'address': 'Shivamogga', 'contact_number': '08182200002', 'email': 'sarji@shivamogga.example', 'hospital_type': 'Super Speciality'},
    {'name': 'Nanjappa Hospital - Shimoga', 'city': 'Shivamogga', 'address': 'Shivamogga', 'contact_number': '08182200003', 'email': 'nanjappa@shivamogga.example', 'hospital_type': 'Multispeciality'},
    {'name': 'Chandragiri Multispeciality Hospital', 'city': 'Shivamogga', 'address': 'Shivamogga', 'contact_number': '08182200004', 'email': 'chandragiri@shivamogga.example', 'hospital_type': 'Multispeciality'},
    {'name': 'Mahalakshmi Multispeciality Hospital', 'city': 'Shivamogga', 'address': 'Shivamogga', 'contact_number': '08182200005', 'email': 'mahalakshmi@shivamogga.example', 'hospital_type': 'Multispeciality'},
    {'name': 'Sri Basaveshwara Hospital', 'city': 'Shivamogga', 'address': 'Shivamogga', 'contact_number': '08182200006', 'email': 'basaveshwara@shivamogga.example', 'hospital_type': 'General'},
    {'name': 'City Hospital', 'city': 'Shivamogga', 'address': 'Shivamogga', 'contact_number': '08182200007', 'email': 'city@shivamogga.example', 'hospital_type': 'General'},
    {'name': 'maAx Super Speciality Hospital', 'city': 'Shivamogga', 'address': 'Shivamogga', 'contact_number': '08182200008', 'email': 'maax@shivamogga.example', 'hospital_type': 'Super Speciality'},
    {'name': 'Sarji Hospital', 'city': 'Shivamogga', 'address': 'Shivamogga', 'contact_number': '08182200009', 'email': 'sarji2@shivamogga.example', 'hospital_type': 'Children Hospital'},
    {'name': 'Government Ayurveda Medical College & Hospital', 'city': 'Shivamogga', 'address': 'Shivamogga', 'contact_number': '08182200010', 'email': 'ayurveda@shivamogga.example', 'hospital_type': 'Government'},
    {'name': 'Esi hospital dispensary nt road', 'city': 'Shivamogga', 'address': 'Shivamogga', 'contact_number': '08182200011', 'email': 'esi@shivamogga.example', 'hospital_type': 'Government'},
    {'name': 'Esi hopital dispensary vinobanagar', 'city': 'Shivamogga', 'address': 'Shivamogga', 'contact_number': '08182200012', 'email': 'esi2@shivamogga.example', 'hospital_type': 'Government'},
    {'name': 'McGann District Hospital (SIMS)', 'city': 'Shivamogga', 'address': 'Shivamogga', 'contact_number': '08182200013', 'email': 'mcgann@shivamogga.example', 'hospital_type': 'District Hospital'},
    {'name': 'Taluk Hospital, Shikaripura', 'city': 'Shikaripura', 'address': 'Shikaripura', 'contact_number': '08183200014', 'email': 'shikaripura@shikaripura.example', 'hospital_type': 'Taluk Hospital'},
    {'name': 'Taluk Government Hospital Honnali', 'city': 'Honnali', 'address': 'Honnali', 'contact_number': '08184200015', 'email': 'honnali@honnali.example', 'hospital_type': 'Taluk Hospital'},
    {'name': 'Taluk General Hospital Sorab', 'city': 'Soraba', 'address': 'Soraba', 'contact_number': '08185200016', 'email': 'soraba@soraba.example', 'hospital_type': 'Taluk Hospital'},
    {'name': 'JC Hospital', 'city': 'Thirthahalli', 'address': 'Thirthahalli', 'contact_number': '08186200017', 'email': 'jc@thirthahalli.example', 'hospital_type': 'Taluk Hospital'},
    {'name': 'Government Hospital Sagar', 'city': 'Sagar', 'address': 'Sagar', 'contact_number': '08187200018', 'email': 'sagar@sagar.example', 'hospital_type': 'Taluk Hospital'},
    {'name': 'Government Hospital Hosanagara', 'city': 'Hosanagara', 'address': 'Hosanagara', 'contact_number': '08188200019', 'email': 'hosanagara@hosanagara.example', 'hospital_type': 'Taluk Hospital'},
    {'name': 'Government Hospital Bhadravati', 'city': 'Bhadravati', 'address': 'Bhadravati', 'contact_number': '08189200020', 'email': 'bhadravati@bhadravati.example', 'hospital_type': 'Taluk Hospital'},
    {'name': 'Government Hospital Tirthahalli', 'city': 'Tirthahalli', 'address': 'Tirthahalli', 'contact_number': '08186200021', 'email': 'tirthahalli@tirthahalli.example', 'hospital_type': 'Government Hospital'},
    {'name': 'Government Hospital Anandapura', 'city': 'Anandapura', 'address': 'Anandapura', 'contact_number': '08182200022', 'email': 'anandapura@anandapura.example', 'hospital_type': 'Community Health Centre'},
    {'name': 'Government Hospital Ripponpet', 'city': 'Ripponpet', 'address': 'Ripponpet', 'contact_number': '08182200023', 'email': 'ripponpet@ripponpet.example', 'hospital_type': 'Community Health Centre'},
    {'name': 'Government Hospital Ayanur', 'city': 'Ayanur', 'address': 'Ayanur', 'contact_number': '08182200024', 'email': 'ayanur@ayanur.example', 'hospital_type': 'Community Health Centre'},
    {'name': 'Government Hospital Kumsi', 'city': 'Kumsi', 'address': 'Kumsi', 'contact_number': '08182200025', 'email': 'kumsi@kumsi.example', 'hospital_type': 'Community Health Centre'},
    {'name': 'Government Hospital Koteganguru', 'city': 'Koteganguru', 'address': 'Koteganguru', 'contact_number': '08182200026', 'email': 'koteganguru@koteganguru.example', 'hospital_type': 'Community Health Centre'},
    {'name': 'Government Hospital Jade', 'city': 'Jade', 'address': 'Jade', 'contact_number': '08182200027', 'email': 'jade@jade.example', 'hospital_type': 'Community Health Centre'},
    {'name': 'Government Hospital Kargal', 'city': 'Kargal', 'address': 'Kargal', 'contact_number': '08182200028', 'email': 'kargal@kargal.example', 'hospital_type': 'Community Health Centre'},
    {'name': 'Government Hospital Nagara', 'city': 'Nagara', 'address': 'Nagara', 'contact_number': '08182200029', 'email': 'nagara@nagara.example', 'hospital_type': 'Community Health Centre'},
    {'name': 'Government Hospital Shiralkoppa', 'city': 'Shiralkoppa', 'address': 'Shiralkoppa', 'contact_number': '08182200030', 'email': 'shiralkoppa@shiralkoppa.example', 'hospital_type': 'Community Health Centre'},
]


class Command(BaseCommand):
    help = 'Seed Karnataka hospital data for district-based search'

    def handle(self, *args, **options):
        created = 0
        for hospital_data in KARNATAKA_HOSPITALS:
            hospital, created_flag = Hospital.objects.get_or_create(
                name=hospital_data['name'],
                defaults={
                    'city': hospital_data['city'],
                    'address': hospital_data['address'],
                    'contact_number': hospital_data['contact_number'],
                    'email': hospital_data['email'],
                    'hospital_type': hospital_data.get('hospital_type', 'General'),
                },
            )
            if created_flag:
                created += 1
        self.stdout.write(self.style.SUCCESS(f'Seeded {created} hospitals'))
