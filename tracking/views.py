from django.urls import reverse_lazy, reverse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from .services import *
from django.views.generic import CreateView
from django.contrib import messages
from .forms import *

ACTIVE_STATUSES = [
    Travel.Status.PENDING,
    Travel.Status.ACCEPTED,
    Travel.Status.IN_PROGRESS,
]


class TravelCreateView(CreateView):
    model = Travel
    form_class = TravelRequestForm
    template_name = 'tracking/request.html'
    success_url = reverse_lazy('tracking:request')

    def form_valid(self, form):
        user = self.request.user
        if Travel.objects.filter(passenger=user, status__in=ACTIVE_STATUSES).exists():
            form.add_error(None, "شما یک سفر فعال دارید. ابتدا آن را تمام یا لغو کنید.")
            return self.form_invalid(form)
        travel = form.instance
        travel.passenger = user
        travel.start_address = get_address(travel.start_lat, travel.start_lng)
        travel.end_address = get_address(travel.end_lat, travel.end_lng)
        messages.success(self.request, "درخواست سفر شما ثبت شد.")
        return super().form_valid(form)

    def form_invalid(self, form):
        print('INVALID:', form.errors.as_json())
        return super().form_invalid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cities"] = CITIES
        return context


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


def driver_requests(request):
    if not request.user.is_driver:
        raise PermissionDenied

    travels = (Travel.objects
               .filter(status=Travel.Status.PENDING, driver__isnull=True)
               # .exclude(passenger=request.user)
               .select_related('passenger')
               .order_by("scheduled_at", "created_at")
               )
    print('1')
    for t in travels:
        print(t)
    return render(request, 'tracking/driver_request.html',
                  {'travels': travels})


@require_POST
def accept_travel(request, travel_id):
    if not request.user.is_driver:
        raise PermissionDenied

    car = Car.objects.filter(user=request.user, is_active=True).first()
    if not car:
        messages.error(request, 'ابتدا اطلاعات ماشین را وارد کنید ')
        return redirect('vehicles:car-add')

    updated = (
        Travel.objects
        .filter(id=travel_id, status=Travel.Status.PENDING, driver__isnull=True)
        # .exclude(passenger=request.user)
        .update(driver=request.user, car=car, status=Travel.Status.ACCEPTED, accepted_at=timezone.now())
    )
    if updated:
        messages.success(request, 'سفر را قبول کردی.')
    else:
        messages.error(request, 'این سفر دیگر در دسترس نیست.')

    return redirect('tracking:driver-requests')
