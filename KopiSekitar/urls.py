from django.urls import path
from . import views

app_name = 'KopiSekitar' 

urlpatterns = [
    path('', views.index, name='index'),
    path('profile/', views.profil, name='profil'),
    path('cafe/', views.daftar_cafe, name='daftar-cafe'),
    path('cafe/<slug:slug>/', views.detail_cafe, name='detail-cafe'),
    path('fasilitas/', views.daftar_fasilitas, name='daftar-fasilitas'),
]
