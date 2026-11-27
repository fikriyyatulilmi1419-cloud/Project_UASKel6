from django.shortcuts import get_object_or_404, render
from .models import Cafe

def detail_cafe(request, slug):
    cafe = get_object_or_404(Cafe, slug=slug)
    return render(request, 'KopiSekitar/Detail.html', {'cafe': cafe})
