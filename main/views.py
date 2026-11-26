from django.shortcuts import render
from detail_cafe.models import Cafe

def index(request):
    cafes = Cafe.objects.all()
    return render(request, 'main/index.html', {'cafes': cafes})

def beranda(request):
    return render(request, 'main/beranda.html')

# Create your views here.
