from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('donor/register/', views.register_donor, name='register_donor'),
    path('request-blood/', views.create_blood_request, name='create_blood_request'),
    path('requests/', views.blood_requests, name='blood_requests'),
    path('requests/<int:request_id>/update-status/', views.update_request_status, name='update_request_status'),
    path('donors/', views.donor_list, name='donor_list'),
    path('karnataka-hospitals/', views.karnataka_hospitals, name='karnataka_hospitals'),
    path('api/hospitals-by-district/', views.hospital_options_by_district, name='hospital_options_by_district'),
    path('api/hospital-autocomplete/', views.hospital_autocomplete, name='hospital_autocomplete'),
    path('dashboard/', views.dashboard, name='dashboard'),
]