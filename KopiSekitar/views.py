from django.shortcuts import render, get_object_or_404
from .models import Cafe, Profile,Fasilitas


def index(request):
    return render(request, 'KopiSekitar/index.html')

def daftar_cafe(request):
    semua_cafe = Cafe.objects.all()
    context = {
        'daftar_cafe': semua_cafe,
    }
    return render(request, 'KopiSekitar/daftar_cafe.html', context)

def detail_cafe(request, slug):
    cafe = get_object_or_404(Cafe, slug=slug)
    return render(request, 'KopiSekitar/detail_cafe.html', {'cafe': cafe})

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