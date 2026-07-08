from django import forms
from .models import Donor, BloodRequest, Hospital


SHIVAMOGGA_TALUKS = [
    'Shivamogga', 'Bhadravathi', 'Soraba', 'Hosanagar', 'Thirthahalli', 'Sagara'
]


class DonorForm(forms.ModelForm):
    class Meta:
        model = Donor
        fields = [
            'full_name',
            'age',
            'blood_group',
            'phone',
            'email',
            'city',
            'address',
            'last_donation_date',
            'is_available',
        ]

        widgets = {
            'last_donation_date': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        placeholders = {
            'full_name': 'Enter donor full name',
            'age': 'Age',
            'phone': 'Mobile number',
            'email': 'name@example.com',
            'city': 'City',
            'address': 'Street, area, landmark',
        }
        for name, field in self.fields.items():
            if name != 'is_available':
                field.widget.attrs.setdefault('class', 'form-control')
            if name in placeholders:
                field.widget.attrs.setdefault('placeholder', placeholders[name])


class BloodRequestForm(forms.ModelForm):
    district = forms.ChoiceField(choices=[('', 'Select Taluk')] + [(d, d) for d in SHIVAMOGGA_TALUKS], required=False)

    class Meta:
        model = BloodRequest
        fields = [
            'patient_name',
            'blood_group',
            'units_required',
            'hospital',
            'city',
            'reason',
            'priority',
            'contact_name',
            'contact_phone',
        ]

        widgets = {
            'reason': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        placeholders = {
            'patient_name': 'Patient full name',
            'units_required': 'Number of units',
            'city': 'City',
            'reason': 'Brief medical reason or situation',
            'contact_name': 'Attendant or coordinator name',
            'contact_phone': 'Contact phone number',
        }
        for name, field in self.fields.items():
            field.widget.attrs.setdefault('class', 'form-control')
            if name in placeholders:
                field.widget.attrs.setdefault('placeholder', placeholders[name])

        self.fields['hospital'].queryset = Hospital.objects.none()
        self.fields['hospital'].empty_label = 'Select hospital'

        district = None
        if self.data.get('district'):
            district = self.data.get('district')
        elif self.instance and self.instance.hospital:
            district = self.instance.hospital.city

        if district:
            self.fields['hospital'].queryset = Hospital.objects.filter(city__icontains=district).order_by('name')
            self.fields['hospital'].label = f'Hospital in {district}'

    def clean(self):
        cleaned_data = super().clean()
        district = cleaned_data.get('district')
        hospital = cleaned_data.get('hospital')

        if district and hospital and not hospital.city.lower().startswith(district.lower()):
            hospital_city = hospital.city
            if district.lower() not in hospital_city.lower():
                self.add_error('hospital', f'Select a hospital located in {district}')

        return cleaned_data
