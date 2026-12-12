
from django.urls import reverse_lazy, reverse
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
    return JsonResponse({"results": search_address(query , city)})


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
