const locationElement = document.getElementById('location');

if (locationElement) {
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            function (position) {
                const latitude = position.coords.latitude;
                const longitude = position.coords.longitude;
                locationElement.textContent = `Lokasi Anda: ${latitude}, ${longitude}`;
            },
            function () {
                locationElement.textContent = 'Gagal mendapatkan lokasi.';
            }
        );
    } else {
        locationElement.textContent = 'Geolokasi tidak didukung oleh browser ini.';
    }
}

const sortNearestBtn = document.getElementById('btn-sort-nearest');
const sortStatusEl = document.getElementById('sort-status');

if (sortNearestBtn) {
    sortNearestBtn.addEventListener('click', function () {
        if (!navigator.geolocation) {
            if (sortStatusEl) {
                sortStatusEl.textContent = 'Geolokasi tidak didukung oleh browser ini.';
            }
            return;
        }

        sortNearestBtn.disabled = true;
        if (sortStatusEl) {
            sortStatusEl.textContent = 'Mengambil lokasi Anda...';
        }

        navigator.geolocation.getCurrentPosition(
            function (position) {
                const params = new URLSearchParams(window.location.search);
                params.set('lat', position.coords.latitude);
                params.set('lng', position.coords.longitude);
                params.set('sort', 'nearest');
                window.location.href = `${window.location.pathname}?${params.toString()}`;
            },
            function (error) {
                sortNearestBtn.disabled = false;
                if (sortStatusEl) {
                    if (error.code === error.PERMISSION_DENIED) {
                        sortStatusEl.textContent = 'Izin lokasi ditolak. Aktifkan izin lokasi di browser untuk mengurutkan berdasarkan jarak terdekat.';
                    } else {
                        sortStatusEl.textContent = 'Gagal mendapatkan lokasi Anda. Silakan coba lagi.';
                    }
                }
            },
            {
                enableHighAccuracy: true,
                timeout: 10000,
                maximumAge: 0,
            }
        );
    });
}
