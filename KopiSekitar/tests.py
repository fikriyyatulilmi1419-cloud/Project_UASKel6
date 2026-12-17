from django.test import TestCase
from django.urls import reverse
from .models import Cafe
from .views import hitung_jarak_km, format_jarak


class DaftarCafeNearestTests(TestCase):
    def setUp(self):
        self.cafe_jauh = Cafe.objects.create(
            name='Kafe Jauh',
            description='Kafe di lokasi jauh',
            address='Jl. Jauh No. 1',
            latitude=-6.2500,
            longitude=106.8500,
        )
        self.cafe_dekat = Cafe.objects.create(
            name='Kafe Dekat',
            description='Kafe di lokasi dekat',
            address='Jl. Dekat No. 2',
            latitude=-6.2010,
            longitude=106.8010,
        )

    def test_hitung_jarak_dan_format(self):
        jarak_nol = hitung_jarak_km(-6.2, 106.8, -6.2, 106.8)
        self.assertAlmostEqual(jarak_nol, 0.0, places=5)
        self.assertEqual(format_jarak(0.45), '450 m')
        self.assertEqual(format_jarak(2.345), '2.35 km')

    def test_daftar_cafe_default_tanpa_lokasi(self):
        response = self.client.get(reverse('KopiSekitar:daftar-cafe'))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['is_sorted_nearest'])
        self.assertContains(response, 'btn-sort-nearest')
        self.assertNotContains(response, 'dari Anda')

    def test_daftar_cafe_urutkan_jarak_terdekat(self):
        response = self.client.get(
            reverse('KopiSekitar:daftar-cafe'),
            {'lat': '-6.2000', 'lng': '106.8000', 'sort': 'nearest'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['is_sorted_nearest'])
        cafes = list(response.context['daftar_cafe'])
        self.assertEqual(cafes[0], self.cafe_dekat)
        self.assertEqual(cafes[1], self.cafe_jauh)
        self.assertContains(response, 'dari Anda')
        self.assertContains(response, 'Reset Urutan')

    def test_daftar_cafe_koordinat_tidak_valid_aman(self):
        response = self.client.get(
            reverse('KopiSekitar:daftar-cafe'),
            {'lat': 'bukan-angka', 'lng': '106.8', 'sort': 'nearest'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['is_sorted_nearest'])
        self.assertFalse(response.context['has_location'])


class LeafletMapViewsTests(TestCase):
    def setUp(self):
        self.cafe = Cafe.objects.create(
            name='Kopi Nusantara',
            description='Kopi spesialti lokal',
            address='Jl. Malioboro No. 10',
            latitude=-7.7928,
            longitude=110.3658,
        )

    def test_index_menampilkan_peta_dan_lokasi_perangkat(self):
        response = self.client.get(reverse('KopiSekitar:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="location"')
        self.assertContains(response, 'id="map"')
        self.assertContains(response, 'leaflet.js')

    def test_detail_cafe_mengirim_data_lokasi_dari_database(self):
        response = self.client.get(
            reverse('KopiSekitar:detail-cafe', kwargs={'slug': self.cafe.slug})
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['lokasi_cafe']['name'], 'Kopi Nusantara')
        self.assertEqual(response.context['lokasi_cafe']['latitude'], -7.7928)
        self.assertEqual(response.context['lokasi_cafe']['longitude'], 110.3658)
        self.assertContains(response, 'id="data-lokasi"')
        self.assertContains(response, 'id="map"')
        self.assertContains(response, 'Kopi Nusantara')
