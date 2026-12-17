from django.contrib import admin
from .models import Cafe ,profile

@admin.register(Cafe)
class CafeAdmin(admin.ModelAdmin):
    list_display = ('name', 'address', 'slug')
    search_fields = ('name', 'address')
    prepopulated_fields = {'slug': ('name',)}
    list_filter = ('rating',)
    
@admin.register(profile)
class profileAdmin(admin.ModelAdmin):
    list_display = ('name', 'email')
    search_fields = ('name', 'email')