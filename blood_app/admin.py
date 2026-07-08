from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Donor, Hospital, BloodInventory, BloodRequest


@admin.register(Donor)
class DonorAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'blood_group', 'city', 'phone', 'is_available')
    list_filter = ('blood_group', 'city', 'is_available')
    search_fields = ('full_name', 'phone', 'email', 'city')


@admin.register(Hospital)
class HospitalAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'contact_number', 'email')
    search_fields = ('name', 'city')


@admin.register(BloodInventory)
class BloodInventoryAdmin(admin.ModelAdmin):
    list_display = ('hospital', 'blood_group', 'units_available', 'updated_at')
    list_filter = ('blood_group', 'hospital')


@admin.register(BloodRequest)
class BloodRequestAdmin(admin.ModelAdmin):
    list_display = ('patient_name', 'blood_group', 'units_required', 'city', 'priority', 'status')
    list_filter = ('blood_group', 'priority', 'status', 'city')
    search_fields = ('patient_name', 'contact_phone', 'city')