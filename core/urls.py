from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns = [
    path('', views.index, name='index'),  # Use the index view function
    path('admin/', admin.site.urls),
    path('cafe/', include('KopiSekitar.urls')),  # Include the URLs from the KopiSekitar app
]
