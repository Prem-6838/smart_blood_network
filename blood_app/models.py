from django.contrib.auth.models import User
from django.db import models

# Create your models here.
from django.db import models


BLOOD_GROUPS = [
    ('A+', 'A+'),
    ('A-', 'A-'),
    ('B+', 'B+'),
    ('B-', 'B-'),
    ('AB+', 'AB+'),
    ('AB-', 'AB-'),
    ('O+', 'O+'),
    ('O-', 'O-'),
]

STATUS_CHOICES = [
    ('Pending', 'Pending'),
    ('Approved', 'Approved'),
    ('Completed', 'Completed'),
    ('Cancelled', 'Cancelled'),
]

PRIORITY_CHOICES = [
    ('Normal', 'Normal'),
    ('Urgent', 'Urgent'),
    ('Critical', 'Critical'),
]

HOSPITAL_TYPES = [
    ('Super Speciality', 'Super Speciality'),
    ('Multispeciality', 'Multispeciality'),
    ('General', 'General'),
    ('Children Hospital', 'Children Hospital'),
    ('Government', 'Government'),
    ('District Hospital', 'District Hospital'),
    ('Taluk Hospital', 'Taluk Hospital'),
    ('Government Hospital', 'Government Hospital'),
    ('Community Health Centre', 'Community Health Centre'),
]


class Donor(models.Model):
    full_name = models.CharField(max_length=100)
    age = models.PositiveIntegerField()
    blood_group = models.CharField(max_length=5, choices=BLOOD_GROUPS)
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    city = models.CharField(max_length=100)
    address = models.TextField()
    last_donation_date = models.DateField(null=True, blank=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} - {self.blood_group}"


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    age = models.PositiveIntegerField(blank=True, null=True)
    photo = models.ImageField(upload_to='profile_photos/', blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} profile"


class Hospital(models.Model):
    name = models.CharField(max_length=150)
    city = models.CharField(max_length=100)
    address = models.TextField()
    contact_number = models.CharField(max_length=15)
    email = models.EmailField()
    hospital_type = models.CharField(max_length=50, choices=HOSPITAL_TYPES, default='General')

    def __str__(self):
        return self.name


class BloodInventory(models.Model):
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE)
    blood_group = models.CharField(max_length=5, choices=BLOOD_GROUPS)
    units_available = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.hospital.name} - {self.blood_group}"


class BloodRequest(models.Model):
    patient_name = models.CharField(max_length=100)
    blood_group = models.CharField(max_length=5, choices=BLOOD_GROUPS)
    units_required = models.PositiveIntegerField()
    hospital = models.ForeignKey(Hospital, on_delete=models.SET_NULL, null=True)
    city = models.CharField(max_length=100)
    reason = models.TextField()
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='Urgent')
    contact_name = models.CharField(max_length=100)
    contact_phone = models.CharField(max_length=15)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.patient_name} needs {self.blood_group}"


class MatchConversation(models.Model):
    blood_request = models.ForeignKey(BloodRequest, on_delete=models.CASCADE, related_name='match_conversations')
    donor = models.ForeignKey(Donor, on_delete=models.CASCADE, related_name='match_conversations')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('blood_request', 'donor')
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.blood_request.blood_group} match: {self.donor.full_name}"


class ChatMessage(models.Model):
    SENDER_CHOICES = [
        ('Requester', 'Requester'),
        ('Donor', 'Donor'),
        ('Coordinator', 'Coordinator'),
    ]

    conversation = models.ForeignKey(MatchConversation, on_delete=models.CASCADE, related_name='messages')
    sender_name = models.CharField(max_length=100)
    sender_role = models.CharField(max_length=20, choices=SENDER_CHOICES)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.sender_role} message from {self.sender_name}"


class ChatNotification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_notifications')
    conversation = models.ForeignKey(MatchConversation, on_delete=models.CASCADE, related_name='notifications')
    message = models.ForeignKey(ChatMessage, on_delete=models.CASCADE, related_name='notifications', null=True, blank=True)
    title = models.CharField(max_length=140)
    body = models.CharField(max_length=240)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} for {self.user.username}"
