from django.db import models
from django.utils.text import slugify
from django.core.validators import MinValueValidator, MaxValueValidator


def validate_max_3_menu(value):
    if not isinstance(value, list):
        raise ValidationError("Format menu harus berupa list JSON (contoh: [{'nama': 'Kopi', 'harga': 15000}]).")
    if len(value) > 3:
        raise ValidationError(f"Maksimal hanya boleh memasukkan 3 menu favorit (saat ini terisi {len(value)} menu).")

class Cafe(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    buka_24_jam = models.BooleanField(default=False, verbose_name="Buka 24 Jam")
    jam_buka = models.TimeField (default='08:00:00', null=True, blank=True)
    jam_tutup = models.TimeField (default='20:00:00', null=True, blank=True)
    foto_url = models.URLField( max_length=200, blank=True, null=True)
    rating = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(5.0)]
    )
    address = models.CharField(max_length=200)
    longitude = models.FloatField(default=0.0)
    latitude = models.FloatField( default=0.0)
    slug = models.SlugField(unique=True, blank=True)

    wifi = models.BooleanField(default=False)
    colokan = models.BooleanField(default=False)
    outdoor = models.BooleanField(default=False)
    musala = models.BooleanField(default=False)
    parkir_luas = models.BooleanField(default=False)
    harga_minuman = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name="Harga Minimum Minuman (Rp)",
        help_text="Masukkan angka saja tanpa titik/koma, contoh: 20000",
    )

    menu_favorit = models.JSONField(
        default=list,
        blank=True,
        validators=[validate_max_3_menu],
        verbose_name="Menu Favorit & Harga (Maks. 3)",
        help_text='Maksimal 3 menu. Contoh: [{"nama": "Kopi Susu", "harga": 18000}, {"nama": "Matcha", "harga": 22000}]'
    )
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
        
    def info_jam_operasional(self):
        if self.buka_24_jam:
            return "Buka 24 Jam"
        elif self.jam_buka and self.jam_tutup:
            return f"{self.jam_buka.strftime('%H:%M')} - {self.jam_tutup.strftime('%H:%M')}"
        return "Jam operasional belum diatur"

    def __str__(self):
        return self.name
