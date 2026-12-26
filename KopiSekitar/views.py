import math
from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from .models import Cafe


def hitung_jarak_km(lat1, lon1, lat2, lon2):
    """Hitung jarak dua titik koordinat (km) menggunakan rumus Haversine."""
    radius_bumi_km = 6371.0
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (
        math.sin(d_lat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(d_lon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return radius_bumi_km * c


def format_jarak(jarak_km):
    """Format jarak ke meter jika < 1 km, atau kilometer jika >= 1 km."""
    if jarak_km < 1.0:
        return f"{round(jarak_km * 1000)} m"
    return f"{jarak_km:.2f} km"


def index(request):
    return render(request, 'KopiSekitar/index.html')


def daftar_cafe(request):
    queryset = Cafe.objects.all()

    # 1. Filter Pencarian ("Cari kafe atau daerah")
    query = request.GET.get('q', '').strip()
    if query:
        queryset = queryset.filter(
            Q(name__icontains=query) | Q(address__icontains=query)
        )

    # 2. Filter Fasilitas ("Butuh apa aja?")
    fasilitas = request.GET.getlist('fasilitas')
    if 'wifi' in fasilitas:
        queryset = queryset.filter(wifi=True)
    if 'colokan' in fasilitas:
        queryset = queryset.filter(colokan=True)
    if 'outdoor' in fasilitas:
        queryset = queryset.filter(outdoor=True)
    if 'musala' in fasilitas:
        queryset = queryset.filter(musala=True)
    if 'parkir_luas' in fasilitas:
        queryset = queryset.filter(parkir_luas=True)
    if '24_jam' in fasilitas:
        queryset = queryset.filter(buka_24_jam=True)

    # 3. Filter Budget per minuman
    budget = request.GET.get('budget')
    if budget == 'under_15':
        queryset = queryset.filter(harga_minuman__lt=15000)
    elif budget == '15_25':
        queryset = queryset.filter(harga_minuman__gte=15000, harga_minuman__lte=25000)
    elif budget == 'above_25':
        queryset = queryset.filter(harga_minuman__gt=25000)

    semua_cafe = list(queryset)

    lat_param = request.GET.get('lat')
    lng_param = request.GET.get('lng')
    sort_mode = request.GET.get('sort')

    has_location = False
    is_sorted_nearest = False
    user_lat = None
    user_lng = None

    if lat_param is not None and lng_param is not None:
        try:
            parsed_lat = float(lat_param)
            parsed_lng = float(lng_param)
            if (
                math.isfinite(parsed_lat)
                and math.isfinite(parsed_lng)
                and -90.0 <= parsed_lat <= 90.0
                and -180.0 <= parsed_lng <= 180.0
            ):
                user_lat = parsed_lat
                user_lng = parsed_lng
                has_location = True

                for cafe in semua_cafe:
                    if cafe.latitude is not None and cafe.longitude is not None:
                        jarak = hitung_jarak_km(
                            user_lat, user_lng, cafe.latitude, cafe.longitude
                        )
                        cafe.jarak_km = jarak
                        cafe.jarak_text = format_jarak(jarak)
                    else:
                        cafe.jarak_km = 9999.0
                        cafe.jarak_text = "-"
        except ValueError:
            pass

    if sort_mode == 'nearest' and has_location:
        semua_cafe.sort(key=lambda c: c.jarak_km)
        is_sorted_nearest = True
    elif sort_mode == 'rating':
        semua_cafe.sort(key=lambda c: c.rating or 0.0, reverse=True)
    elif sort_mode == 'termurah':
        semua_cafe.sort(key=lambda c: (c.harga_minuman is None, c.harga_minuman or 0))

    context = {
        'daftar_cafe': semua_cafe,
        'has_location': has_location,
        'is_sorted_nearest': is_sorted_nearest,
        'user_lat': user_lat,
        'user_lng': user_lng,
        'query': query,
        'selected_fasilitas': fasilitas,
        'selected_budget': budget,
        'selected_sort': sort_mode,
    }
    return render(request, 'KopiSekitar/daftar_cafe.html', context)

def detail_cafe(request, slug):
    cafe = get_object_or_404(Cafe, slug=slug)
    lokasi_cafe = {
        'name': cafe.name,
        'address': cafe.address,
        'latitude': cafe.latitude,
        'longitude': cafe.longitude,
        'slug': cafe.slug,
    }
    return render(
        request,
        'KopiSekitar/detail_cafe.html',
        {
            'cafe': cafe,
            'lokasi_cafe': lokasi_cafe,
        },
    )