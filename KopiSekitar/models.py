from django.db import models
from django.utils.text import slugify


class Cafe(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    jam_buka = models.TimeField (default='08:00:00')
    jam_tutup = models.TimeField (default='20:00:00')
    foto_url = models.URLField( max_length=200, blank=True, null=True)
    rating = models.FloatField( default=0.0)
    address = models.CharField(max_length=200)
    longitude = models.FloatField(default=0.0)
    latitude = models.FloatField( default=0.0)
    slug = models.SlugField(unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)
            slug = base
            n = 1
            while Cafe.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{n}"
                n += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Profile(models.Model):
    name = models.CharField(max_length=50)
    email = models.EmailField()

    def __str__(self):
        return self.name


class Fasilitas(models.Model):
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE, related_name='fasilitas')
    nama = models.CharField(max_length=100)
    tersedia = models.BooleanField(default=True)
    keterangan = models.TextField(blank=True)
    gambar = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name_plural = "fasilitas"

    def __str__(self):
        return f"{self.nama} - {self.cafe.name}"