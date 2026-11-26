from django.shortcuts import render
from .models import Cafe

def detail_cafe(request, slug):
    cafe = Cafe.objects.get(slug=slug)
    return render(request, 'detail_cafe/detail_cafe.html', {'cafe': cafe})

