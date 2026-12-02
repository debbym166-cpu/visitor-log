from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .decorators import roles_required
from .forms import SearchForm, VisitRequestForm
from .models import ResidentProfile, Visit


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')


@login_required
def dashboard(request):
    profile = request.user.resident_profile
    if profile.role == ResidentProfile.Role.RESIDENT:
        visits = Visit.objects.filter(resident=request.user)
        return render(request, 'visits/resident_dashboard.html', {
            'visits': visits,
            'pending_count': visits.filter(status=Visit.Status.PENDING).count(),
        })

    visits = Visit.objects.exclude(
        status__in=[Visit.Status.DECLINED, Visit.Status.CHECKED_OUT],
    ).select_related('resident', 'resident__resident_profile', 'recorded_by')
    return render(request, 'visits/security_dashboard.html', {
        'visits': visits,
        'pending_count': visits.filter(status=Visit.Status.PENDING).count(),
        'on_site_count': visits.filter(status=Visit.Status.CHECKED_IN).count(),
        'can_search': profile.role == ResidentProfile.Role.SUPERVISOR,
    })


@roles_required(ResidentProfile.Role.SECURITY, ResidentProfile.Role.SUPERVISOR)
def create_visit(request):
    if request.method == 'POST':
        form = VisitRequestForm(request.POST)
        if form.is_valid():
            visit = form.save(commit=False)
            visit.recorded_by = request.user
            visit.save()
            messages.success(request, 'Visit request sent to the resident.')
            return redirect('dashboard')
    else:
        form = VisitRequestForm()
    return render(request, 'visits/visit_form.html', {'form': form})


@roles_required(ResidentProfile.Role.RESIDENT)
@require_POST
def respond_to_visit(request, visit_id):
    visit = get_object_or_404(Visit, pk=visit_id, resident=request.user)
    if visit.status != Visit.Status.PENDING:
        messages.error(request, 'This visit request has already been answered.')
        return redirect('dashboard')

    decision = request.POST.get('decision')
    if decision not in (Visit.Status.APPROVED, Visit.Status.DECLINED):
        return HttpResponseForbidden('Invalid visit decision.')

    visit.status = decision
    visit.responded_at = timezone.now()
    visit.resident_response = request.POST.get('response', '').strip()[:240]
    visit.save(update_fields=['status', 'responded_at', 'resident_response'])
    messages.success(request, f'Visit {visit.get_status_display().lower()}.')
    return redirect('dashboard')


@roles_required(ResidentProfile.Role.SECURITY, ResidentProfile.Role.SUPERVISOR)
@require_POST
def check_in(request, visit_id):
    visit = get_object_or_404(Visit, pk=visit_id)
    if visit.status != Visit.Status.APPROVED:
        messages.error(request, 'Only resident-approved visits can be checked in.')
        return redirect('dashboard')
    visit.status = Visit.Status.CHECKED_IN
    visit.checked_in_at = timezone.now()
    visit.save(update_fields=['status', 'checked_in_at'])
    messages.success(request, f'{visit.visitor_name} checked in.')
    return redirect('dashboard')


@roles_required(ResidentProfile.Role.SECURITY, ResidentProfile.Role.SUPERVISOR)
@require_POST
def check_out(request, visit_id):
    visit = get_object_or_404(Visit, pk=visit_id)
    if visit.status != Visit.Status.CHECKED_IN:
        messages.error(request, 'Only visitors currently on site can be checked out.')
        return redirect('dashboard')
    visit.status = Visit.Status.CHECKED_OUT
    visit.checked_out_at = timezone.now()
    visit.save(update_fields=['status', 'checked_out_at'])
    messages.success(request, f'{visit.visitor_name} checked out.')
    return redirect('dashboard')


@roles_required(ResidentProfile.Role.SUPERVISOR)
def supervisor_search(request):
    form = SearchForm(request.GET or None)
    visits = Visit.objects.select_related(
        'resident', 'resident__resident_profile', 'recorded_by',
    )
    if form.is_valid():
        data = form.cleaned_data
        query = data.get('q')
        unit = data.get('unit')
        if query:
            visits = visits.filter(
                Q(visitor_name__icontains=query)
                | Q(resident__first_name__icontains=query)
                | Q(resident__last_name__icontains=query)
                | Q(resident__username__icontains=query)
            )
        if unit:
            visits = visits.filter(resident__resident_profile__unit_number__icontains=unit)
        if data.get('status'):
            visits = visits.filter(status=data['status'])
        if data.get('from_date'):
            visits = visits.filter(requested_at__date__gte=data['from_date'])
        if data.get('to_date'):
            visits = visits.filter(requested_at__date__lte=data['to_date'])
    total_count = visits.count()
    return render(request, 'visits/supervisor_search.html', {
        'form': form,
        'visits': visits[:250],
        'result_limit': total_count > 250,
    })
