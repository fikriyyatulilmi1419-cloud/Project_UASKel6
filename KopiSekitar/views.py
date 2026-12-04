from django.shortcuts import render, get_object_or_404
from .models import Cafe, profile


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
    identitas = profile.objects.all()
    context = {
        'profile': identitas,
    }
    return render (request, 'KopiSekitar/profile.html', context )