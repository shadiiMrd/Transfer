from geopy.geocoders import Nominatim

CITIES = {
    "tehran":      {"name": "تهران",      "lat": 35.6892, "lng": 51.3890},  # تهران
    "karaj":       {"name": "کرج",        "lat": 35.8327, "lng": 50.9916},  # البرز
    "qom":         {"name": "قم",         "lat": 34.6416, "lng": 50.8746},  # قم
    "arak":        {"name": "اراک",       "lat": 34.0954, "lng": 49.7013},  # مرکزی
    "qazvin":      {"name": "قزوین",      "lat": 36.2797, "lng": 50.0049},  # قزوین
    "rasht":       {"name": "رشت",        "lat": 37.2808, "lng": 49.5832},  # گیلان
    "sari":        {"name": "ساری",       "lat": 36.5633, "lng": 53.0601},  # مازندران
    "gorgan":      {"name": "گرگان",      "lat": 36.8427, "lng": 54.4439},  # گلستان
    "tabriz":      {"name": "تبریز",      "lat": 38.0962, "lng": 46.2738},  # آذربایجان شرقی
    "urmia":       {"name": "ارومیه",     "lat": 37.5527, "lng": 45.0761},  # آذربایجان غربی
    "ardabil":     {"name": "اردبیل",     "lat": 38.2498, "lng": 48.2933},  # اردبیل
    "zanjan":      {"name": "زنجان",      "lat": 36.6765, "lng": 48.4963},  # زنجان
    "sanandaj":    {"name": "سنندج",      "lat": 35.3219, "lng": 46.9862},  # کردستان
    "kermanshah":  {"name": "کرمانشاه",   "lat": 34.3277, "lng": 47.0778},  # کرمانشاه
    "hamedan":     {"name": "همدان",      "lat": 34.7992, "lng": 48.5146},  # همدان
    "khorramabad": {"name": "خرم‌آباد",   "lat": 33.4878, "lng": 48.3558},  # لرستان
    "ilam":        {"name": "ایلام",      "lat": 33.6374, "lng": 46.4227},  # ایلام
    "ahvaz":       {"name": "اهواز",      "lat": 31.3183, "lng": 48.6706},  # خوزستان
    "shahrekord":  {"name": "شهرکرد",     "lat": 32.3256, "lng": 50.8644},  # چهارمحال و بختیاری
    "yasuj":       {"name": "یاسوج",      "lat": 30.6682, "lng": 51.5880},  # کهگیلویه و بویراحمد
    "bushehr":     {"name": "بوشهر",      "lat": 28.9234, "lng": 50.8203},  # بوشهر
    "shiraz":      {"name": "شیراز",      "lat": 29.5918, "lng": 52.5837},  # فارس
    "bandar_abbas": {"name": "بندرعباس",  "lat": 27.1865, "lng": 56.2808},  # هرمزگان
    "zahedan":     {"name": "زاهدان",     "lat": 29.4963, "lng": 60.8629},  # سیستان و بلوچستان
    "kerman":      {"name": "کرمان",      "lat": 30.2839, "lng": 57.0834},  # کرمان
    "yazd":        {"name": "یزد",        "lat": 31.8974, "lng": 54.3569},  # یزد
    "isfahan":     {"name": "اصفهان",     "lat": 32.6546, "lng": 51.6680},  # اصفهان
    "semnan":      {"name": "سمنان",      "lat": 35.5769, "lng": 53.3920},  # سمنان
    "birjand":     {"name": "بیرجند",     "lat": 32.8649, "lng": 59.2211},  # خراسان جنوبی
    "mashhad":     {"name": "مشهد",       "lat": 36.2605, "lng": 59.6168},  # خراسان رضوی
    "bojnord":     {"name": "بجنورد",     "lat": 37.4747, "lng": 57.3290},  # خراسان شمالی
}

CITY_BOX_DELTA = 0.3  # حدود ۳۰ کیلومتر از مرکز شهر به هر طرف

def get_address(lat, lng):
    try:
        geolocator = Nominatim(user_agent="travel-request-site", timeout=5)
        location = geolocator.reverse((lat, lng), language="fa")
        return location.address[:500] if location else "آدرس نامشخص"
    except:
        return "آدرس نامشخص"


def search_address(query, city_key,limit=5):
    city = CITIES.get(city_key)
    if not city:
        return []

    d = CITY_BOX_DELTA

    viewbox = [
        (city["lat"] + d, city["lng"] - d),
        (city["lat"] - d, city["lng"] + d),
    ]

    try:
        geolocator = Nominatim(user_agent="travel-request-site", timeout=5)
        locations = geolocator.geocode(
            query,
            exactly_one=False,
            limit=limit,
            language="fa",
            country_codes="ir",
            viewbox=viewbox,
            bounded=True,
        )
    except Exception:
        return []

    if not locations:
        return []

    return [
        {"address": loc.address, "lat": loc.latitude, "lng": loc.longitude}
        for loc in locations
    ]