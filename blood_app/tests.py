from django.test import TestCase
from django.urls import reverse
from django.core.management import call_command

from .models import Donor, Hospital


class KarnatakaSearchTests(TestCase):
    def setUp(self):
        Donor.objects.create(
            full_name='Asha Rao',
            age=29,
            blood_group='O+',
            phone='9876543210',
            email='asha@example.com',
            city='Bagalkot',
            address='Main Road',
            is_available=True,
        )
        Donor.objects.create(
            full_name='Naveen Kumar',
            age=34,
            blood_group='A+',
            phone='9123456780',
            email='naveen@example.com',
            city='Mysuru',
            address='Temple Street',
            is_available=True,
        )
        Hospital.objects.create(
            name='Suyog Hospital',
            city='Bagalkot',
            address='Near Bus Stand',
            contact_number='0801234567',
            email='suyog@example.com',
        )
        Hospital.objects.create(
            name='Kaveri Medical Center',
            city='Mysuru',
            address='Ring Road',
            contact_number='0807654321',
            email='kaveri@example.com',
        )

    def test_donor_list_filters_by_short_district_query(self):
        response = self.client.get(reverse('donor_list'), {'city': 'ba'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Asha Rao')
        self.assertNotContains(response, 'Naveen Kumar')

    def test_hospital_search_returns_karnataka_results_for_short_query(self):
        response = self.client.get(reverse('karnataka_hospitals'), {'q': 'ba'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Suyog Hospital')
        self.assertNotContains(response, 'Kaveri Medical Center')

    def test_create_request_page_lists_hospitals_for_selected_district(self):
        response = self.client.get(reverse('create_blood_request'), {'district': 'Bagalkot'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Hospitals in Bagalkot')
        self.assertContains(response, 'Suyog Hospital')

    def test_hospital_json_endpoint_returns_district_hospitals(self):
        response = self.client.get(reverse('hospital_options_by_district'), {'district': 'Bagalkot'})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/json')
        self.assertIn('Suyog Hospital', response.json()['hospitals'][0]['name'])

    def test_hospital_json_endpoint_uses_fallback_sample_hospitals_when_db_is_empty(self):
        Hospital.objects.all().delete()

        response = self.client.get(reverse('hospital_options_by_district'), {'district': 'Mysuru'})

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['hospitals'])
        self.assertTrue(any(h['name'] == 'JSS Hospital' for h in response.json()['hospitals']))

    def test_seed_karnataka_hospitals_command_loads_catalog(self):
        Hospital.objects.all().delete()

        call_command('seed_karnataka_hospitals')

        self.assertTrue(Hospital.objects.filter(city__icontains='Mysuru').exists())
        self.assertTrue(Hospital.objects.filter(city__icontains='Bengaluru').exists())
