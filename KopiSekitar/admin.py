from django.contrib import admin
from .models import Cafe

@admin.register(Cafe)
class CafeAdmin(admin.ModelAdmin):
    list_display = ('name', 'address', 'harga_minuman', 'slug')
    search_fields = ('name', 'address')
    prepopulated_fields = {'slug': ('name',)}
    list_filter = ('rating',)