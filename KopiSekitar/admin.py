from django.contrib import admin
from .models import Cafe,Profile,Fasilitas

class FasilitasInline(admin.TabularInline):
    model = Fasilitas
    extra = 1

@admin.register(Cafe)
class CafeAdmin(admin.ModelAdmin):
    list_display = ('name', 'address', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [FasilitasInline]

admin.register(Profile)
admin.site.register(Fasilitas)
