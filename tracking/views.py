import json
from django.urls import reverse_lazy, reverse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.views.generic import CreateView
from django.contrib import messages
from django.db.models.functions import Coalesce
from django.db import IntegrityError
from django.core.paginator import Paginator
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.contrib.auth import get_user_model
from .models import Travel
from .services import *
from .forms import *
from .models import *
from .filters import *

ACTIVE_STATUSES = [
    Travel.Status.PENDING,
    Travel.Status.ACCEPTED,
    Travel.Status.IN_PROGRESS,
]


class TravelCreateView(LoginRequiredMixin, CreateView):
    model = Travel
    form_class = TravelRequestForm
    template_name = 'tracking/request.html'

    def get_success_url(self):
        return reverse_lazy(
            'tracking:travel_acceptance_waiting', kwargs={'travel_id': self.object.id})

    def form_valid(self, form):
        User = get_user_model()
        travel = form.save(commit=False)  # هنوز ذخیره نشده
        travel.passenger = self.request.user
        travel.start_address = get_address(travel.start_lat, travel.start_lng)
        travel.end_address = get_address(travel.end_lat, travel.end_lng)

        with transaction.atomic():
            # ۱. قفل
            User.objects.select_for_update().get(id=self.request.user.id)

            # ۲. بررسی
            duplicate = Travel.objects.filter(
                passenger=self.request.user,
                status__in=[Travel.Status.PENDING, Travel.Status.ACCEPTED],
                start_lat=travel.start_lat,
                start_lng=travel.start_lng,
                end_lat=travel.end_lat,
                end_lng=travel.end_lng,
                scheduled_at=travel.scheduled_at,
            ).first()

            # ۳. ذخیره
            if duplicate:
                self.object = duplicate
            else:
                travel.save()
                self.object = travel
                messages.success(self.request, 'درخواست سفر شما ثبت شد.')

        return redirect(self.get_success_url())

    def form_invalid(self, form):
        print('INVALID:', form.errors.as_json())
        return super().form_invalid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cities'] = CITIES
        return context


def travel_acceptance_waiting(request, travel_id):
    travel = get_object_or_404(Travel, id=travel_id, passenger=request.user)

    # اگر مهلت تمام شده، فقط وقتی هنوز PENDING است لغو کن
    if travel.is_expired:
        now = timezone.now()
        Travel.objects.filter(id=travel.id, status=Travel.Status.PENDING).update(
            status=Travel.Status.CANCELED,
            canceled_at=now,
            cancel_reason='راننده‌ای پیدا نشد',
        )
        travel.refresh_from_db()  # شاید همان لحظه راننده قبول کرده باشد

    if travel.status == Travel.Status.CANCELED:
        messages.warning(request, 'متاسفانه راننده‌ای برای سفر پیدا نشد.')
        return redirect('tracking:request')

    if travel.status != Travel.Status.PENDING:
        return redirect('tracking:travel_detail', travel_id=travel.id)

    return render(request, 'tracking/travel_acceptance_waiting.html',
                  {'travel': travel})


def driver_requests(request):
    if not request.user.is_driver:
        raise PermissionDenied

    travels = (Travel.objects
               .filter(status=Travel.Status.PENDING, driver__isnull=True)
               .filter(Q(scheduled_at__isnull=True) | Q(scheduled_at__gt=timezone.now()))
               .exclude(passenger=request.user)
               .select_related('passenger')
               .order_by('-created_at'))

    page_obj = Paginator(travels, 10).get_page(request.GET.get('page'))

    return render(request, 'tracking/driver_request.html',
                  {'travels': page_obj, 'page_obj': page_obj})


@require_POST
def accept_travel(request, travel_id):
    if not request.user.is_driver:
        raise PermissionDenied

    car = Car.objects.filter(user=request.user, is_active=True).first()
    if not car:
        messages.error(request, 'ابتدا اطلاعات ماشین را وارد کنید ')
        return redirect('vehicles:car-add')

    now = timezone.now()

    travel = (
        Travel.objects
        .filter(id=travel_id, status=Travel.Status.PENDING, driver__isnull=True)
        .filter(Q(scheduled_at__isnull=True) | Q(scheduled_at__gt=now))
        # .exclude(passenger=request.user)
        .first()
    )
    if not travel:
        messages.error(request, 'این سفر دیگر در دسترس نیست.')
        return redirect('tracking:driver-requests')

    start = travel.scheduled_at or now
    window = Travel.TRIP_WINDOW
    conflict = (Travel.objects
                .filter(driver=request.user,
                        status__in=[Travel.Status.ACCEPTED, Travel.Status.IN_PROGRESS])
                .annotate(start=Coalesce('scheduled_at', 'accepted_at'))
                .filter(start__gt=start - window, start__lt=start + window)
                .exists()
                )

    if conflict:
        messages.error(request, 'این سفر با یکی از سفرهای دیگرت تداخل زمانی دارد.')
        return redirect('tracking:driver-requests')

    updated = (
        Travel.objects
        .filter(id=travel.id, status=Travel.Status.PENDING, driver__isnull=True)
        .update(driver=request.user, car=car,
                status=Travel.Status.ACCEPTED, accepted_at=now)
    )
    if updated:
        messages.success(request, 'سفر را قبول کردی.')
        return redirect('tracking:travel_detail', travel_id=travel.id)

    messages.error(request, 'این سفر دیگر در دسترس نیست.')
    return redirect('tracking:driver-requests')


def travel_lists(request):
    travels = (Travel.objects
               .filter(Q(passenger=request.user) | Q(driver=request.user))
               .select_related('passenger', 'driver', 'car')
               )

    travel_filter = TravelFilter(request.GET, travels, request=request)
    paginator = Paginator(travel_filter.qs, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    params = request.GET.copy()
    params.pop('page', None)
    return render(request, 'tracking/travel_lists.html', {
        'filter': travel_filter,
        'page_obj': page_obj,
        'page_range': paginator.get_elided_page_range(page_obj.number, on_each_side=1, on_ends=1),
        'querystring': params.urlencode(),
    })


def travel_detail(request, travel_id):
    travel = get_object_or_404(Travel.objects.select_related('passenger', 'driver', 'car'),
                               id=travel_id)
    if request.user not in (travel.passenger, travel.driver):
        raise PermissionDenied
    return render(request, 'tracking/travel_details.html',
                  {'travel': travel, 'is_driver': request.user == travel.driver})


@require_POST
def start_travel(request, travel_id):
    now = timezone.now()

    travel = Travel.objects.filter(
        id=travel_id, driver=request.user, status=Travel.Status.ACCEPTED).first()

    if not travel:
        messages.error(request, 'امکان شروع این سفر نیست1.')
        return redirect('tracking:driver-requests')

    if not travel.can_start:
        messages.error(request, f'شروع این سفر از {travel.start_opens_jalali} فعال می‌شود.')
        return redirect('tracking:travel_detail', travel_id=travel.id)

    try:
        updated = (
            Travel.objects
            .filter(id=travel.id, driver=request.user, status=Travel.Status.ACCEPTED)
            .update(status=Travel.Status.IN_PROGRESS, started_at=now)
        )
    except IntegrityError:
        messages.error(request, 'سفر دیگری از شما در حال انجام است.')
        return redirect('tracking:travel_detail', travel_id=travel.id)

    if updated:
        messages.success(request, 'سفر شروع شد.')
    else:
        messages.error(request, 'امکان شروع این سفر نیست2.')
    return redirect('tracking:travel_detail', travel_id=travel.id)


@require_POST
def end_travel(request, travel_id):
    updated = (
        Travel.objects
        .filter(id=travel_id, driver=request.user, status=Travel.Status.IN_PROGRESS)
        .update(status=Travel.Status.COMPLETED, ended_at=timezone.now())
    )
    if updated:
        messages.success(request, 'سفر به پایان رسید.')
    else:
        messages.error(request, 'امکان پایان این سفر نیست.')
    return redirect('tracking:travel_detail', travel_id=travel_id)


@require_POST
def canceled_travel(request, travel_id):
    travel = get_object_or_404(Travel, id=travel_id, passenger=request.user)
    form = TravelCanceledForm(request.POST)

    if not form.is_valid():
        messages.error(request, 'علت لغو را درست وارد کنید')
        return redirect('tracking:request')

    updated = Travel.objects.filter(
        pk=travel.pk,
        status__in=[Travel.Status.PENDING, Travel.Status.ACCEPTED],
    ).update(
        status=Travel.Status.CANCELED,
        canceled_at=timezone.now(),
        cancel_reason=form.cleaned_data['cancel_reason'],
    )

    if updated:
        messages.success(request, 'سفر لغو شد')
    else:
        messages.error(request, 'امکان لغو این درخواست وجود ندارد')

    return redirect('tracking:request')


@require_POST
def travel_rating(request, travel_id):
    travel = get_object_or_404(Travel,
                               id=travel_id, passenger=request.user,
                               status=Travel.Status.COMPLETED)

    rating_form = TravelRateForm(request.POST)
    if rating_form.is_valid():
        _, created = TravelRate.objects.get_or_create(travel=travel,
                                                      defaults={'rate': rating_form.cleaned_data['rate']}, )
        if created:
            messages.success(request, 'امتیاز شما ثبت شد')
        else:
            messages.error(request, 'قبلاً به این سفر امتیاز داده‌اید')

    else:
        messages.error(request, 'امتیاز معتبر نیست')

    return redirect('tracking:travel_detail', travel_id=travel.id)


@require_POST
def update_location(request, travel_id):
    is_active = (Travel.objects
                 .filter(id=travel_id, driver=request.user, status=Travel.Status.IN_PROGRESS).exists())

    if not is_active:
        return JsonResponse({'ok': False, 'error': 'not_active'}, status=409)

    try:
        data = json.loads(request.body)
        lat = float(data['lat'])
        lng = float(data['lng'])

    except (KeyError, ValueError, TypeError):
        return JsonResponse({'ok': False, 'error': 'bad_data'}, status=400)

    if not (-90 <= lat <= 90 and -180 <= lng <= 180):
        return JsonResponse({'ok': False, 'error': 'bad_data'}, status=400)

    TravelLocation.objects.create(travel_id=travel_id, lat=lat, lng=lng)
    return JsonResponse({'ok': True})


@require_GET
def geocode_search(request):
    query = request.GET.get("q", "").strip()
    city = request.GET.get("city", "").strip()
    if len(query) < 3 or city not in CITIES:
        return JsonResponse({"results": []})
    return JsonResponse({"results": search_address(query, city)})


@require_GET
def reverse_geocode(request):
    try:
        lat = float(request.GET["lat"])
        lng = float(request.GET["lng"])
    except (KeyError, ValueError):
        return JsonResponse({"error": "مختصات نامعتبر است."}, status=400)

    if not (-90 <= lat <= 90 and -180 <= lng <= 180):
        return JsonResponse({"error": "مختصات خارج از محدوده است."}, status=400)

    return JsonResponse({"address": get_address(lat, lng)})


def travel_location(request, travel_id):
    travel = get_object_or_404(Travel, pk=travel_id)
    if request.user not in (travel.passenger, travel.driver):
        raise PermissionDenied

    last = travel.locations.order_by('-created_at').first()
    return JsonResponse({
        'status': travel.status,
        'lat': last.lat if last else None,
        'lng': last.lng if last else None,
    })
