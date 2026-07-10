from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Donor, Hospital, BloodInventory, BloodRequest, UserProfile, MatchConversation, ChatMessage, ChatNotification


@admin.register(Donor)
class DonorAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'blood_group', 'city', 'phone', 'is_available')
    list_filter = ('blood_group', 'city', 'is_available')
    search_fields = ('full_name', 'phone', 'email', 'city')


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'updated_at')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'user__email')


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


@admin.register(MatchConversation)
class MatchConversationAdmin(admin.ModelAdmin):
    list_display = ('blood_request', 'donor', 'updated_at')
    list_filter = ('blood_request__blood_group', 'blood_request__city')
    search_fields = ('blood_request__patient_name', 'donor__full_name', 'donor__phone')


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('sender_name', 'sender_role', 'conversation', 'created_at')
    list_filter = ('sender_role', 'created_at')
    search_fields = ('sender_name', 'message')


@admin.register(ChatNotification)
class ChatNotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('user__username', 'title', 'body')
