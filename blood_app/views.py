from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect
from django.db.models import Sum, Q
from django.http import JsonResponse
from .models import Donor, BloodRequest, BloodInventory, Hospital
from .forms import DonorForm, BloodRequestForm


SHIVAMOGGA_TALUKS = [
    'Shivamogga', 'Bhadravathi', 'Soraba', 'Hosanagar', 'Thirthahalli', 'Sagara'
]


def home(request):
    total_donors = Donor.objects.count()
    active_requests = BloodRequest.objects.filter(status='Pending').count()
    available_units = BloodInventory.objects.aggregate(
        total=Sum('units_available')
    )['total'] or 0

    return render(request, 'blood_app/home.html', {
        'total_donors': total_donors,
        'active_requests': active_requests,
        'available_units': available_units,
    })


def register_donor(request):
    if request.method == 'POST':
        form = DonorForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('donor_list')
    else:
        form = DonorForm()

    return render(request, 'blood_app/register_donor.html', {'form': form})


def create_blood_request(request):
    district = request.GET.get('district') or request.POST.get('district')
    form = BloodRequestForm(request.POST or None, initial={'district': district} if district else None)

    if district:
        form.fields['hospital'].queryset = Hospital.objects.filter(city__icontains=district).order_by('name')
        form.fields['district'].initial = district

    if request.method == 'POST':
        if form.is_valid():
            form.save()
            return redirect('blood_requests')

    hospitals_by_district = {}
    for district_name in SHIVAMOGGA_TALUKS:
        hospitals_by_district[district_name] = list(
            Hospital.objects.filter(city__icontains=district_name).order_by('name')
        )

    selected_hospitals = []
    if district:
        selected_hospitals = list(Hospital.objects.filter(city__icontains=district).order_by('name'))

    return render(request, 'blood_app/create_request.html', {
        'form': form,
        'district': district,
        'districts': SHIVAMOGGA_TALUKS,
        'selected_hospitals': selected_hospitals,
        'hospitals_by_district': hospitals_by_district,
    })


def hospital_options_by_district(request):
    district = request.GET.get('district', '').strip()
    hospitals = []

    if district:
        hospitals = list(
            Hospital.objects.filter(city__icontains=district).order_by('name').values('id', 'name', 'city', 'address', 'hospital_type')
        )

    return JsonResponse({'hospitals': hospitals})


def hospital_autocomplete(request):
    """API endpoint for hospital autocomplete search"""
    query = request.GET.get('q', '').strip()
    hospitals = []
    
    if len(query) >= 2:
        hospitals = list(
            Hospital.objects.filter(name__icontains=query).order_by('name').values('id', 'name', 'city', 'hospital_type')[:20]
        )
    
    return JsonResponse({'hospitals': hospitals})


def blood_requests(request):
    requests = BloodRequest.objects.all().order_by('-created_at')
    return render(request, 'blood_app/blood_requests.html', {'requests': requests})


def donor_list(request):
    blood_group = request.GET.get('blood_group')
    city = request.GET.get('city')

    donors = Donor.objects.filter(is_available=True)

    if blood_group:
        donors = donors.filter(blood_group=blood_group)

    if city:
        query = city.strip()
        district_matches = [district for district in SHIVAMOGGA_TALUKS if query.lower() in district.lower()]
        donor_query = Q(city__icontains=query)

        if district_matches:
            donor_query |= Q(city__in=district_matches)

        donors = donors.filter(donor_query)

    return render(request, 'blood_app/donor_list.html', {'donors': donors})


def karnataka_hospitals(request):
    query = request.GET.get('q', '').strip()
    hospital_filter = Q()

    for district in SHIVAMOGGA_TALUKS:
        hospital_filter |= Q(city__icontains=district)

    hospitals = Hospital.objects.filter(hospital_filter).order_by('name')

    if query:
        search_terms = [query]
        if len(query) >= 2:
            search_terms.append(query[:2])

        q_filter = Q()
        for term in search_terms:
            q_filter |= Q(name__icontains=term)
            q_filter |= Q(city__icontains=term)
            q_filter |= Q(address__icontains=term)

        hospitals = hospitals.filter(q_filter)

        if not hospitals.exists():
            district_matches = [district for district in SHIVAMOGGA_TALUKS if query.lower() in district.lower()]
            if district_matches:
                hospitals = Hospital.objects.filter(city__in=district_matches).order_by('name')

    return render(request, 'blood_app/karnataka_hospitals.html', {
        'hospitals': hospitals,
        'query': query,
        'districts': SHIVAMOGGA_TALUKS,
    })


def dashboard(request):
    total_donors = Donor.objects.count()
    total_requests = BloodRequest.objects.count()
    pending_requests = BloodRequest.objects.filter(status='Pending').count()
    completed_requests = BloodRequest.objects.filter(status='Completed').count()

    return render(request, 'blood_app/dashboard.html', {
        'total_donors': total_donors,
        'total_requests': total_requests,
        'pending_requests': pending_requests,
        'completed_requests': completed_requests,
    })


def update_request_status(request, request_id):
    blood_request = BloodRequest.objects.get(id=request_id)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(BloodRequest._meta.get_field('status').choices):
            blood_request.status = new_status
            blood_request.save()
            return redirect('blood_requests')
    
    return render(request, 'blood_app/update_request_status.html', {
        'blood_request': blood_request,
        'status_choices': BloodRequest._meta.get_field('status').choices,
    })