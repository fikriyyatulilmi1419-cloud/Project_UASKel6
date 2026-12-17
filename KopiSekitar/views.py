import math
from django.shortcuts import render, get_object_or_404
from .models import Cafe, Profile,Fasilitas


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
    semua_cafe = list(Cafe.objects.all())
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
                    jarak = hitung_jarak_km(
                        user_lat, user_lng, cafe.latitude, cafe.longitude
                    )
                    cafe.jarak_km = jarak
                    cafe.jarak_text = format_jarak(jarak)

                if sort_mode == 'nearest':
                    semua_cafe.sort(key=lambda c: c.jarak_km)
                    is_sorted_nearest = True
        except ValueError:
            pass

    context = {
        'daftar_cafe': semua_cafe,
        'has_location': has_location,
        'is_sorted_nearest': is_sorted_nearest,
        'user_lat': user_lat,
        'user_lng': user_lng,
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

def profil(request):
    identitas = Profile.objects.all()
    context = {
        'profile': identitas,
    }
    return render(request, 'KopiSekitar/profile.html', context)
from .models import Cafe, Profile, Fasilitas

# ... fungsi lain tetap ...

def daftar_fasilitas(request):
    semua_fasilitas = Fasilitas.objects.select_related('cafe').order_by('cafe__name', 'nama')
    return render(request, 'KopiSekitar/fasilitas.html', {'daftar_fasilitas': semua_fasilitas})