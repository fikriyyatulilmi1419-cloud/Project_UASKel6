from django.db import models
from django.utils.text import slugify
from django.core.validators import MinValueValidator, MaxValueValidator

class Cafe(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    jam_buka = models.TimeField (default='08:00:00')
    jam_tutup = models.TimeField (default='20:00:00')
    foto_url = models.URLField( max_length=200, blank=True, null=True)
    rating = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(5.0)]
    )
    address = models.CharField(max_length=200)
    longitude = models.FloatField(default=0.0)
    latitude = models.FloatField( default=0.0)
    slug = models.SlugField(unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class profile(models.Model):
    name = models.CharField(max_length=50)
    email = models.EmailField()
