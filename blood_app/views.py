from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Q, Count
from django.http import Http404
from django.http import JsonResponse
from django.urls import reverse
from urllib.parse import urlencode
from .models import BLOOD_GROUPS, Donor, BloodRequest, BloodInventory, Hospital, UserProfile, MatchConversation, ChatNotification
from .forms import AccountRegisterForm, AccountProfileForm, DonorForm, BloodRequestForm, UserProfilePhotoForm, ChatMessageForm


SHIVAMOGGA_TALUKS = [
    'Shivamogga', 'Bhadravathi', 'Soraba', 'Hosanagar', 'Thirthahalli', 'Sagara'
]


def is_request_donor_match(blood_request, donor):
    return (
        donor.is_available
        and donor.blood_group == blood_request.blood_group
        and donor.city.strip().lower() == blood_request.city.strip().lower()
    )


def get_conversation_users(conversation):
    donor_user = User.objects.filter(
        Q(username=conversation.donor.phone) | Q(email__iexact=conversation.donor.email)
    ).first()
    requester_user = User.objects.filter(username=conversation.blood_request.contact_phone).first()
    return {
        'Donor': donor_user,
        'Requester': requester_user,
    }


def get_participant_role(user, blood_request, donor):
    if not user.is_authenticated:
        return None
    if user.is_staff or user.is_superuser:
        return 'Coordinator'
    if user.username == donor.phone or (user.email and user.email.lower() == donor.email.lower()):
        return 'Donor'
    if user.username == blood_request.contact_phone:
        return 'Requester'
    return None


def notify_conversation_participants(conversation, message, sender_user):
    participant_users = get_conversation_users(conversation)
    recipients = [
        participant
        for participant in participant_users.values()
        if participant is not None and participant != sender_user
    ]
    for recipient in recipients:
        ChatNotification.objects.create(
            user=recipient,
            conversation=conversation,
            message=message,
            title=f"New message from {message.sender_name}",
            body=f"{conversation.blood_request.blood_group} request chat in {conversation.blood_request.city}",
        )


def get_user_matching_donor(user, blood_request):
    if not user.is_authenticated:
        return None

    donor_query = Q(phone=user.username)
    if user.email:
        donor_query |= Q(email__iexact=user.email)

    return Donor.objects.filter(
        donor_query,
        is_available=True,
        blood_group=blood_request.blood_group,
        city__iexact=blood_request.city,
    ).first()


def get_user_matching_request(user, donor):
    if not user.is_authenticated:
        return None

    return BloodRequest.objects.filter(
        contact_phone=user.username,
        blood_group=donor.blood_group,
        city__iexact=donor.city,
    ).order_by('-created_at').first()


def home(request):
    total_donors = Donor.objects.count()
    active_requests = BloodRequest.objects.filter(status='Pending').count()
    available_units = BloodInventory.objects.aggregate(
        total=Sum('units_available')
    )['total'] or 0
    pending_requests = BloodRequest.objects.filter(status='Pending').select_related('hospital')
    urgent_request = (
        pending_requests.order_by('-created_at').first()
        or BloodRequest.objects.select_related('hospital').order_by('-created_at').first()
    )
    priority_request = (
        pending_requests.filter(priority='Critical').order_by('-created_at').first()
        or pending_requests.filter(priority='Urgent').order_by('-created_at').first()
        or pending_requests.order_by('-created_at').first()
        or urgent_request
    )

    return render(request, 'blood_app/home.html', {
        'total_donors': total_donors,
        'active_requests': active_requests,
        'available_units': available_units,
        'urgent_request': urgent_request,
        'priority_request': priority_request,
    })


def account_register(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = AccountRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            return redirect('home')
    else:
        form = AccountRegisterForm()

    return render(request, 'blood_app/account_register.html', {'form': form})


def account_login(request):
    if request.user.is_authenticated:
        return redirect('home')

    next_url = request.GET.get('next') or request.POST.get('next') or reverse('home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            auth_login(request, form.get_user())
            return redirect(next_url)
    else:
        form = AuthenticationForm()

    return render(request, 'blood_app/account_login.html', {
        'form': form,
        'next': next_url,
    })


def account_logout(request):
    auth_logout(request)
    return redirect('home')


@login_required(login_url='account_login')
def user_profile(request):
    user = request.user
    profile, _ = UserProfile.objects.get_or_create(user=user)

    account_form = AccountProfileForm(user=user, profile=profile)
    photo_form = UserProfilePhotoForm(instance=profile)
    is_editing = False

    if request.method == 'POST' and request.POST.get('form_type') == 'profile':
        is_editing = True
        account_form = AccountProfileForm(request.POST, user=user, profile=profile)
        photo_form = UserProfilePhotoForm(request.POST, request.FILES, instance=profile)
        if account_form.is_valid() and photo_form.is_valid():
            user = account_form.save()
            if request.FILES.get('photo'):
                photo_form.save()
            return redirect('user_profile')

    phone = user.username
    full_name = user.get_full_name() or user.first_name or 'LifeLink User'
    donor_records = Donor.objects.filter(Q(email__iexact=user.email) | Q(phone=phone)).order_by('-created_at')
    request_records = BloodRequest.objects.filter(contact_phone=phone).order_by('-created_at')

    return render(request, 'blood_app/user_profile.html', {
        'full_name': full_name,
        'phone': phone,
        'profile': profile,
        'account_form': account_form,
        'photo_form': photo_form,
        'is_editing': is_editing,
        'donor_records': donor_records,
        'request_records': request_records,
        'donor_count': donor_records.count(),
        'request_count': request_records.count(),
        'active_request_count': request_records.filter(status='Pending').count(),
    })


@login_required(login_url='account_login')
def register_donor(request):
    if request.method == 'POST':
        form = DonorForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('donor_list')
    else:
        form = DonorForm()

    return render(request, 'blood_app/register_donor.html', {'form': form})


def donor_terms(request):
    return render(request, 'blood_app/donor_terms.html')


@login_required(login_url='account_login')
def create_blood_request(request):
    district = request.GET.get('district') or request.POST.get('district')
    form_data = None

    if request.method == 'POST':
        form_data = request.POST.copy()
        if district:
            form_data['city'] = district

    form = BloodRequestForm(form_data, initial={'district': district, 'city': district} if district else None)

    if district:
        form.fields['hospital'].queryset = Hospital.objects.filter(city__icontains=district).order_by('name')
        form.fields['district'].initial = district

    if request.method == 'POST':
        if form.is_valid():
            blood_request = form.save()
            query = urlencode({
                'blood_group': blood_request.blood_group,
                'city': blood_request.city,
                'matched_request': blood_request.id,
            })
            return redirect(f"{reverse('donor_list')}?{query}")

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
    blood_group = request.GET.get('blood_group', '').strip()
    city = request.GET.get('city', '').strip()
    status = request.GET.get('status', '').strip()
    priority = request.GET.get('priority', '').strip()
    requests = BloodRequest.objects.select_related('hospital')
    all_requests = BloodRequest.objects.all()

    if blood_group:
        requests = requests.filter(blood_group=blood_group)

    if city:
        requests = requests.filter(city__icontains=city)

    if status in {'Pending', 'Approved', 'Completed', 'Cancelled'}:
        requests = requests.filter(status=status)

    if priority in {'Normal', 'Urgent', 'Critical'}:
        requests = requests.filter(priority=priority)

    requests = requests.order_by('-created_at')
    for blood_request in requests:
        blood_request.matched_donor_count = Donor.objects.filter(
            is_available=True,
            blood_group=blood_request.blood_group,
            city__iexact=blood_request.city,
        ).count()
        blood_request.current_user_donor = get_user_matching_donor(request.user, blood_request)
        blood_request.user_is_requester = (
            request.user.is_authenticated and request.user.username == blood_request.contact_phone
        )

    return render(request, 'blood_app/blood_requests.html', {
        'requests': requests,
        'total_requests': requests.count(),
        'pending_requests': requests.filter(status='Pending').count(),
        'approved_requests': requests.filter(status='Approved').count(),
        'completed_requests': requests.filter(status='Completed').count(),
        'critical_requests': requests.filter(priority='Critical').exclude(status__in=['Completed', 'Cancelled']).count(),
        'all_request_count': all_requests.count(),
        'all_pending_count': all_requests.filter(status='Pending').count(),
        'all_approved_count': all_requests.filter(status='Approved').count(),
        'all_completed_count': all_requests.filter(status='Completed').count(),
        'all_critical_count': all_requests.filter(priority='Critical').exclude(status__in=['Completed', 'Cancelled']).count(),
        'blood_group': blood_group,
        'city': city,
        'status': status,
        'priority': priority,
        'blood_groups': BLOOD_GROUPS,
        'districts': SHIVAMOGGA_TALUKS,
    })


def current_blood_request(request):
    blood_request = (
        BloodRequest.objects.filter(status='Pending').select_related('hospital').order_by('-created_at').first()
        or BloodRequest.objects.select_related('hospital').order_by('-created_at').first()
    )

    return render(request, 'blood_app/current_blood_request.html', {
        'blood_request': blood_request,
    })


def blood_request_detail(request, request_id):
    blood_request = get_object_or_404(
        BloodRequest.objects.select_related('hospital'),
        id=request_id,
    )

    return render(request, 'blood_app/current_blood_request.html', {
        'blood_request': blood_request,
    })


def donor_list(request):
    blood_group = request.GET.get('blood_group')
    city = request.GET.get('city')
    matched_request = request.GET.get('matched_request')

    donors = Donor.objects.filter(is_available=True)
    all_available_donors = Donor.objects.filter(is_available=True)

    if blood_group:
        donors = donors.filter(blood_group=blood_group)

    if city:
        query = city.strip()
        district_matches = [district for district in SHIVAMOGGA_TALUKS if query.lower() in district.lower()]
        donor_query = Q(city__icontains=query)

        if district_matches:
            donor_query |= Q(city__in=district_matches)

        donors = donors.filter(donor_query)

    matched_blood_request = None
    if matched_request:
        matched_blood_request = get_object_or_404(BloodRequest, id=matched_request)

    for donor in donors:
        donor.chat_request = None
        if matched_blood_request and request.user.is_authenticated:
            user_matches_donor = (
                request.user.username == donor.phone
                or (request.user.email and request.user.email.lower() == donor.email.lower())
            )
            user_matches_requester = request.user.username == matched_blood_request.contact_phone
            if user_matches_donor or user_matches_requester:
                donor.chat_request = matched_blood_request

        if donor.chat_request is None:
            donor.chat_request = get_user_matching_request(request.user, donor)

    return render(request, 'blood_app/donor_list.html', {
        'donors': donors,
        'blood_group': blood_group or '',
        'city': city or '',
        'blood_groups': BLOOD_GROUPS,
        'districts': SHIVAMOGGA_TALUKS,
        'matched_request': matched_request,
        'matched_blood_request': matched_blood_request,
        'total_available_donors': all_available_donors.count(),
        'available_locations': all_available_donors.values('city').distinct().count(),
        'available_blood_groups': all_available_donors.values('blood_group').distinct().count(),
    })


@login_required(login_url='account_login')
def match_chat(request, request_id, donor_id):
    blood_request = get_object_or_404(
        BloodRequest.objects.select_related('hospital'),
        id=request_id,
    )
    donor = get_object_or_404(Donor, id=donor_id)

    if not is_request_donor_match(blood_request, donor):
        raise Http404('Chat is available only for matching donor and request profiles.')

    participant_role = get_participant_role(request.user, blood_request, donor)
    if not participant_role:
        raise Http404('Chat is available only to the matched donor, requester, or coordinator account.')

    conversation, _ = MatchConversation.objects.get_or_create(
        blood_request=blood_request,
        donor=donor,
    )
    ChatNotification.objects.filter(
        user=request.user,
        conversation=conversation,
        is_read=False,
    ).update(is_read=True)

    if request.method == 'POST':
        form = ChatMessageForm(request.POST, user=request.user)
        if form.is_valid():
            chat_message = form.save(commit=False)
            chat_message.conversation = conversation
            chat_message.sender_name = request.user.get_full_name() or request.user.first_name or request.user.username
            chat_message.sender_role = participant_role
            chat_message.save()
            conversation.save(update_fields=['updated_at'])
            notify_conversation_participants(conversation, chat_message, request.user)
            return redirect('match_chat', request_id=blood_request.id, donor_id=donor.id)
    else:
        form = ChatMessageForm(user=request.user)

    return render(request, 'blood_app/match_chat.html', {
        'blood_request': blood_request,
        'donor': donor,
        'conversation': conversation,
        'messages': conversation.messages.all(),
        'form': form,
        'participant_role': participant_role,
        'chat_partner_name': blood_request.contact_name if participant_role == 'Donor' else donor.full_name,
    })


@login_required(login_url='account_login')
def notifications(request):
    user_notifications = ChatNotification.objects.filter(user=request.user).select_related(
        'conversation__blood_request',
        'conversation__donor',
        'message',
    )
    return render(request, 'blood_app/notifications.html', {
        'notifications': user_notifications,
        'unread_count': user_notifications.filter(is_read=False).count(),
    })


def karnataka_hospitals(request):
    query = request.GET.get('q', '').strip()
    selected_taluk = request.GET.get('taluk', '').strip()
    hospital_taluks = [
        {'name': 'Shivamogga', 'places': ['Shivamogga', 'Ayanur', 'Kumsi', 'Koteganguru']},
        {'name': 'Bhadravati', 'places': ['Bhadravati', 'Bhadravathi']},
        {'name': 'Sagar', 'places': ['Sagar', 'Sagara', 'Anandapura', 'Kargal']},
        {'name': 'Shikaripura', 'places': ['Shikaripura', 'Shiralkoppa']},
        {'name': 'Soraba', 'places': ['Soraba', 'Jade']},
        {'name': 'Thirthahalli', 'places': ['Thirthahalli', 'Tirthahalli']},
        {'name': 'Hosanagara', 'places': ['Hosanagara', 'Hosanagar', 'Nagara', 'Ripponpet']},
    ]

    district_places = [place for taluk in hospital_taluks for place in taluk['places']]
    hospitals = Hospital.objects.filter(city__in=district_places).order_by('name')
    total_hospitals = hospitals.count()

    for taluk in hospital_taluks:
        taluk['count'] = Hospital.objects.filter(city__in=taluk['places']).count()

    if selected_taluk:
        selected = next((taluk for taluk in hospital_taluks if taluk['name'].lower() == selected_taluk.lower()), None)
        hospitals = hospitals.filter(city__in=selected['places']) if selected else hospitals.none()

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

    return render(request, 'blood_app/karnataka_hospitals.html', {
        'hospitals': hospitals,
        'query': query,
        'selected_taluk': selected_taluk,
        'taluk_options': hospital_taluks,
        'total_hospitals': total_hospitals,
    })


def dashboard(request):
    total_donors = Donor.objects.count()
    available_donors = Donor.objects.filter(is_available=True).count()
    total_requests = BloodRequest.objects.count()
    pending_requests = BloodRequest.objects.filter(status='Pending').count()
    approved_requests = BloodRequest.objects.filter(status='Approved').count()
    completed_requests = BloodRequest.objects.filter(status='Completed').count()
    active_requests = pending_requests + approved_requests
    urgent_requests = BloodRequest.objects.filter(
        priority__in=['Urgent', 'Critical'],
        status__in=['Pending', 'Approved'],
    ).count()
    recent_requests = BloodRequest.objects.select_related('hospital').order_by('-created_at')[:6]
    urgent_cases = BloodRequest.objects.select_related('hospital').filter(
        priority__in=['Urgent', 'Critical'],
        status__in=['Pending', 'Approved'],
    ).order_by('-created_at')[:4]
    demand_counts = {
        item['blood_group']: item['count']
        for item in BloodRequest.objects.filter(status__in=['Pending', 'Approved'])
        .values('blood_group')
        .annotate(count=Count('id'))
    }
    max_demand = max(demand_counts.values(), default=0)
    blood_demand = [
        {
            'group': blood_group,
            'count': demand_counts.get(blood_group, 0),
            'percent': round((demand_counts.get(blood_group, 0) / max_demand) * 100) if max_demand else 0,
        }
        for blood_group, _label in BLOOD_GROUPS
    ]
    completion_rate = round((completed_requests / total_requests) * 100) if total_requests else 0
    availability_rate = round((available_donors / total_donors) * 100) if total_donors else 0

    return render(request, 'blood_app/dashboard.html', {
        'total_donors': total_donors,
        'available_donors': available_donors,
        'total_requests': total_requests,
        'pending_requests': pending_requests,
        'approved_requests': approved_requests,
        'completed_requests': completed_requests,
        'active_requests': active_requests,
        'urgent_requests': urgent_requests,
        'recent_requests': recent_requests,
        'urgent_cases': urgent_cases,
        'blood_demand': blood_demand,
        'completion_rate': completion_rate,
        'availability_rate': availability_rate,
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
