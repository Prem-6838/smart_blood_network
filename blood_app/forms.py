import re

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Donor, BloodRequest, Hospital, UserProfile, ChatMessage


SHIVAMOGGA_TALUKS = [
    'Shivamogga', 'Bhadravathi', 'Soraba', 'Hosanagar', 'Thirthahalli', 'Sagara'
]


class AccountRegisterForm(UserCreationForm):
    full_name = forms.CharField(max_length=150, required=True)
    age = forms.IntegerField(min_value=1, max_value=120, required=True)
    email = forms.EmailField(required=True, label='Gmail')
    phone = forms.CharField(max_length=10, required=True)

    class Meta:
        model = User
        fields = ['full_name', 'age', 'email', 'phone', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        placeholders = {
            'full_name': 'Enter your full name',
            'age': 'Age',
            'email': 'yourname@gmail.com',
            'phone': '10-digit phone number',
            'password1': 'Create a password',
            'password2': 'Confirm password',
        }
        for name, field in self.fields.items():
            field.widget.attrs.setdefault('class', 'form-control')
            field.widget.attrs.setdefault('placeholder', placeholders.get(name, field.label))

        self.fields['phone'].widget.attrs.update({
            'autocomplete': 'tel',
            'inputmode': 'numeric',
            'maxlength': '10',
        })
        self.fields['age'].widget.attrs.update({
            'min': '1',
            'max': '120',
        })

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if not re.fullmatch(r'\d{10}', phone):
            raise forms.ValidationError('Enter a valid 10-digit phone number.')
        if User.objects.filter(username=phone).exists():
            raise forms.ValidationError('An account with this phone number already exists.')
        return phone

    def save(self, commit=True):
        user = super().save(commit=False)
        full_name = self.cleaned_data['full_name'].strip()
        name_parts = full_name.split(' ', 1)
        user.first_name = name_parts[0]
        user.last_name = name_parts[1] if len(name_parts) > 1 else ''
        user.email = self.cleaned_data['email']
        user.username = self.cleaned_data['phone']
        if commit:
            user.save()
            UserProfile.objects.create(user=user, age=self.cleaned_data['age'])
        return user


class AccountProfileForm(forms.Form):
    full_name = forms.CharField(max_length=150, required=True)
    age = forms.IntegerField(min_value=1, max_value=120, required=True)
    email = forms.EmailField(required=True, label='Gmail')
    phone = forms.CharField(max_length=10, required=True)

    def __init__(self, *args, user=None, profile=None, **kwargs):
        self.user = user
        self.profile = profile
        initial = kwargs.pop('initial', {})
        if user is not None and not initial:
            initial = {
                'full_name': user.get_full_name() or user.first_name,
                'age': profile.age if profile else None,
                'email': user.email,
                'phone': user.username,
            }
        super().__init__(*args, initial=initial, **kwargs)

        placeholders = {
            'full_name': 'Enter your full name',
            'age': 'Age',
            'email': 'yourname@gmail.com',
            'phone': '10-digit phone number',
        }
        for name, field in self.fields.items():
            field.widget.attrs.setdefault('class', 'form-control')
            field.widget.attrs.setdefault('placeholder', placeholders[name])

        self.fields['phone'].widget.attrs.update({
            'autocomplete': 'tel',
            'inputmode': 'numeric',
            'maxlength': '10',
        })
        self.fields['age'].widget.attrs.update({
            'min': '1',
            'max': '120',
        })

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        existing = User.objects.filter(email__iexact=email)
        if self.user is not None:
            existing = existing.exclude(pk=self.user.pk)
        if existing.exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if not re.fullmatch(r'\d{10}', phone):
            raise forms.ValidationError('Enter a valid 10-digit phone number.')
        existing = User.objects.filter(username=phone)
        if self.user is not None:
            existing = existing.exclude(pk=self.user.pk)
        if existing.exists():
            raise forms.ValidationError('An account with this phone number already exists.')
        return phone

    def save(self):
        full_name = self.cleaned_data['full_name'].strip()
        name_parts = full_name.split(' ', 1)
        self.user.first_name = name_parts[0]
        self.user.last_name = name_parts[1] if len(name_parts) > 1 else ''
        self.user.email = self.cleaned_data['email']
        self.user.username = self.cleaned_data['phone']
        self.user.save(update_fields=['first_name', 'last_name', 'email', 'username'])
        self.profile.age = self.cleaned_data['age']
        self.profile.save(update_fields=['age', 'updated_at'])
        return self.user


class DonorForm(forms.ModelForm):
    terms_accepted = forms.BooleanField(required=True)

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
            'city': forms.Select(choices=[('', 'Select Taluk')] + [(taluk, taluk) for taluk in SHIVAMOGGA_TALUKS]),
            'address': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        placeholders = {
            'full_name': 'Enter donor full name',
            'age': 'Age',
            'phone': 'Mobile number',
            'email': 'name@example.com',
            'address': 'Street, area, landmark',
        }
        for name, field in self.fields.items():
            if name not in ['is_available', 'terms_accepted']:
                field.widget.attrs.setdefault('class', 'form-control')
            if name in placeholders:
                field.widget.attrs.setdefault('placeholder', placeholders[name])

        self.fields['city'].label = 'Taluk'
        self.fields['phone'].widget.attrs.update({
            'autocomplete': 'tel',
            'inputmode': 'numeric',
            'maxlength': '10',
        })
        self.fields['email'].widget.attrs.setdefault('autocomplete', 'email')
        self.fields['full_name'].widget.attrs.setdefault('autocomplete', 'name')
        self.fields['last_donation_date'].widget.attrs.setdefault('class', 'form-control')
        self.fields['last_donation_date'].widget.attrs.setdefault('placeholder', 'Select date')


class UserProfilePhotoForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['photo']
        widgets = {
            'photo': forms.FileInput(attrs={'class': 'profile-photo-input', 'accept': 'image/*'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['photo'].label = 'Profile Photo'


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
            'city': forms.HiddenInput(),
            'contact_phone': forms.TextInput(attrs={
                'autocomplete': 'tel',
                'inputmode': 'numeric',
                'maxlength': '10',
                'title': 'Enter a valid contact phone number',
            }),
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
            self.fields['city'].initial = district

        self.fields['contact_phone'].max_length = 10
        self.fields['contact_phone'].widget.attrs['maxlength'] = '10'

    def clean(self):
        cleaned_data = super().clean()
        district = cleaned_data.get('district')
        hospital = cleaned_data.get('hospital')

        if district and hospital and not hospital.city.lower().startswith(district.lower()):
            hospital_city = hospital.city
            if district.lower() not in hospital_city.lower():
                self.add_error('hospital', f'Select a hospital located in {district}')

        return cleaned_data

    def clean_contact_phone(self):
        contact_phone = self.cleaned_data.get('contact_phone', '').strip()
        if not re.fullmatch(r'\d{10}', contact_phone):
            raise forms.ValidationError('Enter a valid 10-digit contact phone number.')

        return contact_phone


class ChatMessageForm(forms.ModelForm):
    class Meta:
        model = ChatMessage
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 1}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        placeholders = {
            'message': 'Type here...',
        }
        for name, field in self.fields.items():
            field.widget.attrs.setdefault('class', 'form-control')
            if name in placeholders:
                field.widget.attrs.setdefault('placeholder', placeholders[name])

    def clean_message(self):
        message = self.cleaned_data.get('message', '').strip()
        if len(message) < 2:
            raise forms.ValidationError('Enter a message before sending.')
        return message
