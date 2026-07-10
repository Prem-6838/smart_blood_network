from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('account/register/', views.account_register, name='account_register'),
    path('account/login/', views.account_login, name='account_login'),
    path('account/logout/', views.account_logout, name='account_logout'),
    path('account/profile/', views.user_profile, name='user_profile'),
    path('donor/register/', views.register_donor, name='register_donor'),
    path('donor/terms/', views.donor_terms, name='donor_terms'),
    path('request-blood/', views.create_blood_request, name='create_blood_request'),
    path('requests/current/', views.current_blood_request, name='current_blood_request'),
    path('requests/', views.blood_requests, name='blood_requests'),
    path('requests/<int:request_id>/', views.blood_request_detail, name='blood_request_detail'),
    path('requests/<int:request_id>/update-status/', views.update_request_status, name='update_request_status'),
    path('donors/', views.donor_list, name='donor_list'),
    path('matches/<int:request_id>/donors/<int:donor_id>/chat/', views.match_chat, name='match_chat'),
    path('notifications/', views.notifications, name='notifications'),
    path('karnataka-hospitals/', views.karnataka_hospitals, name='karnataka_hospitals'),
    path('api/hospitals-by-district/', views.hospital_options_by_district, name='hospital_options_by_district'),
    path('api/hospital-autocomplete/', views.hospital_autocomplete, name='hospital_autocomplete'),
    path('dashboard/', views.dashboard, name='dashboard'),
]
