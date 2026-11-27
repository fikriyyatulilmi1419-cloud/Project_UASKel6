from django.urls import path
from . import views

app_name = 'detail_cafe'

urlpatterns = [
    path('<slug:slug>/', views.detail_cafe, name='detail-cafe'),  

]