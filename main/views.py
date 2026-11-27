from django.shortcuts import render
from detail_cafe.models import Cafe


def beranda(request):
    cafes = Cafe.objects.all()
    context = {
        'cafes': cafes
    }
    return render(request, 'main/beranda.html', context)

# Create your views here.
