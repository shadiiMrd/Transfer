import json
import requests
from django.urls import reverse
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, Http404
from django.views.decorators.http import require_http_methods
from django.core.paginator import Paginator
from tracking.filters import *
from tracking.models import *
from django.utils import timezone


def request(request):
    return render(request, "tracking/request.html")


@require_http_methods(["POST"])
def geocode(request):
    """
    Handle location search request.
    Sends query to OpenStreetMap Nominatim API
    and returns formatted results.
    """

    try:
        # Parse JSON body
        data = json.loads(request.body)
        query = data.get("query", "").strip()
        is_city_search = data.get("city_search", False)

        # Validate input
        if not query:
            return JsonResponse({"error": "Query is required"}, status=400)

        # Nominatim API endpoint
        url = "https://nominatim.openstreetmap.org/search"

        # Request parameters
        params = {
            "q": query,
            "format": "json",
            "accept-language": "fa,en",
            "countrycodes": "ir",
            "limit": 10 if is_city_search else 15,
            "addressdetails": 1,
            "dedupe": 1,
        }

        # If user searches only for cities
        if is_city_search:
            params["featuretype"] = "city"

        # Send request to Nominatim
        response = requests.get(
            url,
            params=params,
            headers={"User-Agent": "YourApp/1.0"},
            timeout=10,
        )

        response.raise_for_status()
        results = response.json()

        formatted_results = []

        # Format API response
        for result in results:
            address = result.get("address", {})
            result_type = determine_result_type(result)

            formatted_results.append({
                "display_name": result.get("display_name", ""),
                "name": result.get("name", ""),
                "lat": result.get("lat"),
                "lon": result.get("lon"),
                "type": result_type,
                "importance": result.get("importance", 0),
                "is_city": result_type in ["شهر", "اداری"],
                "city": address.get("city"),
                "province": address.get("state"),
            })

        # Sort results:
        # 1. Cities first
        # 2. Higher importance first
        formatted_results.sort(
            key=lambda x: (
                0 if x["is_city"] else 1,
                -x["importance"]
            )
        )

        return JsonResponse(formatted_results, safe=False)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


# ==========================================================
# API: Save Route
# ==========================================================

@require_http_methods(["POST"])
def save_route(request):
    """
    Save route information.
    Currently returns processed data.
    Can be extended to save in database.
    """

    try:
        data = json.loads(request.body)

        start = data.get("start", {})
        end = data.get("end", {})
        distance = data.get("distance", 0)
        duration = data.get("time", 0)
        instructions = data.get("instructions", [])

        # Example: Here you can save to database

        return JsonResponse({
            "status": "success",
            "message": "Route saved successfully",
            "data": {
                "start": start,
                "end": end,
                "distance_km": f"{distance / 1000:.2f}",
                "duration_minutes": f"{duration / 60:.0f}",
                "instructions_count": len(instructions),
            }
        })

    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=500)


# ==========================================================
# API: Get Routes (Optional)
# ==========================================================

@require_http_methods(["GET"])
def get_route(request):
    """
    Retrieve saved routes.
    Currently returns empty list.
    Can be connected to database later.
    """

    return JsonResponse({"routes": []})


# ==========================================================
# Utility Function
# ==========================================================

def determine_result_type(result):
    """
    Convert OSM type to user-friendly Persian label.
    """

    type_map = {
        "administrative": "اداری",
        "city": "شهر",
        "town": "شهر",
        "village": "روستا",
        "hamlet": "دهکده",
        "suburb": "حومه",
        "quarter": "محله",
        "neighbourhood": "همسایگی",
        "street": "خیابان",
        "road": "جاده",
        "highway": "اتوبان",
        "path": "مسیر",
        "building": "ساختمان",
        "place": "مکان",
        "waterway": "آبراه",
        "railway": "راه‌آهن",
        "natural": "طبیعی",
        "landuse": "کاربری زمین",
        "amenity": "امکانات",
        "tourism": "گردشگری",
        "historic": "تاریخی",
        "leisure": "تفریحی",
        "shop": "فروشگاه",
        "office": "دفتر",
        "healthcare": "سلامت",
    }

    return type_map.get(result.get("type", ""), "")


@require_http_methods(["POST"])
def send_request(request):
    try:
        data = json.loads(request.body)

        # Handle nested structure
        start_data = data.get("start", {})
        end_data = data.get("end", {})

        Travel.objects.create(
            user=request.user,
            start_lat=start_data.get("lat"),
            start_lng=start_data.get("lng"),
            end_lat=end_data.get("lat"),
            end_lng=end_data.get("lng"),
        )

        # Return JSON with redirect URL instead of redirect
        return JsonResponse({
            "success": True,
            "redirect": reverse('tracking:request')
        })

    except Exception as e:
        print(f"Error: {str(e)}")  # Add this for debugging
        return JsonResponse({"error": str(e)}, status=500)


def driver_request(request):
    if request.user.is_admin:
        requests = Travel.objects.order_by('-created_at')
    elif request.user.is_driver:
        requests = Travel.objects.filter(status__exact='در انتضار تایید').order_by('-created_at')
    else:
        requests = Travel.objects.filter(user_id=request.user.id).order_by(
            '-created_at')

    paginator = Paginator(requests, 3)
    page_num = request.GET.get('page')
    page_obj = paginator.get_page(page_num)
    return render(request, "tracking/driver_request.html",
                  {"requests": requests, 'page_num': page_num, 'page_obj': page_obj})


@require_http_methods(["POST"])
def accept_travel(request, travel_id):
    travel = get_object_or_404(Travel, id=travel_id)
    car = get_object_or_404(Car, user_id=request.user.id , is_active=True)

    travel.status = 'تایید شد'
    travel.driver = request.user
    travel.start_time = timezone.now()
    travel.car = car

    travel.save()
    return redirect('tracking:travel', travel_id=travel_id)


def travel(request, travel_id):
    travel = get_object_or_404(Travel, id=travel_id)

    if request.user not in [travel.user, travel.driver]:
        raise Http404()
    return render(request, "tracking/travel.html",
                  {'travel': travel})


@require_http_methods(["POST"])
@require_http_methods(["POST"])
def change_travel_status(request, travel_id):
    travel = get_object_or_404(Travel, id=travel_id)

    data = json.loads(request.body)
    print(data.get("status"))

    travel.status = data.get("status")

    if data.get("status") == 'رسیدن به مقصد' or data.get("status") == 'کنسل':
        travel.end_time = timezone.now()

    travel.save()

    return JsonResponse({
        "success": True,
        "status": travel.status
    })


def report(request):
    if request.user.is_admin:
        travels = Travel.objects.order_by('-created_at')
    elif request.user.is_driver:
        travels = Travel.objects.filter(driver_id=request.user.id).order_by('-created_at')
    else:
        travels = Travel.objects.filter(user_id=request.user.id).order_by('-created_at')

    travel_filter = TrackingReportFilter(request.GET, queryset=travels)

    paginator = Paginator(travel_filter.qs, 10)
    page_num = request.GET.get('page')
    page_obj = paginator.get_page(page_num)

    query_params = request.GET.copy()
    query_params.pop('page', None)

    return render(request, "tracking/report.html",
                  {'travels': travels, 'travel_count': travels.count(), 'page_obj': page_obj,
                   'travel_filter': travel_filter})
