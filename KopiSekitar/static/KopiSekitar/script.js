const LEAFLET_FALLBACK_CDNS = [
    {
        css: 'https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.css',
        js: 'https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.js',
    },
    {
        css: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css',
        js: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js',
    },
];

function ensureLeafletCss() {
    const hasLeafletCss = Array.from(document.styleSheets).some(function (sheet) {
        try {
            return Boolean(sheet.href && sheet.href.includes('leaflet'));
        } catch (_) {
            return false;
        }
    });

    if (!hasLeafletCss) {
        const link = document.createElement('link');
        link.rel = 'stylesheet';
        link.href = LEAFLET_FALLBACK_CDNS[0].css;
        document.head.appendChild(link);
    }
}

function createBaseMap(elementId, lat, lng, zoom) {
    ensureLeafletCss();
    const container = document.getElementById(elementId);
    if (container) {
        container.textContent = '';
    }

    const map = L.map(elementId).setView([lat, lng], zoom);
    const primaryTiles = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        attribution: '&copy; OpenStreetMap contributors',
    });

    let tileLoaded = false;
    let tileErrorCount = 0;
    let fallbackApplied = false;

    primaryTiles.on('tileload', function () {
        tileLoaded = true;
    });

    primaryTiles.on('tileerror', function () {
        tileErrorCount += 1;
        if (!tileLoaded && !fallbackApplied && tileErrorCount >= 3) {
            fallbackApplied = true;
            map.removeLayer(primaryTiles);
            L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png', {
                maxZoom: 19,
                attribution: '&copy; OpenStreetMap contributors &copy; CARTO',
            }).addTo(map);
        }
    });

    primaryTiles.addTo(map);
    setTimeout(function () {
        map.invalidateSize();
    }, 150);

    return map;
}

function createPopupContent(title, subtitle) {
    const container = document.createElement('div');
    const titleEl = document.createElement('b');
    titleEl.textContent = title;
    container.appendChild(titleEl);

    if (subtitle) {
        container.appendChild(document.createElement('br'));
        container.appendChild(document.createTextNode(subtitle));
    }
    return container;
}

function loadFallbackLeaflet(index, onReady, onFail) {
    if (typeof L !== 'undefined') {
        onReady();
        return;
    }
    if (index >= LEAFLET_FALLBACK_CDNS.length) {
        onFail();
        return;
    }

    const cdn = LEAFLET_FALLBACK_CDNS[index];
    const link = document.createElement('link');
    link.rel = 'stylesheet';
    link.href = cdn.css;
    document.head.appendChild(link);

    const script = document.createElement('script');
    script.src = cdn.js;
    script.onload = function () {
        if (typeof L !== 'undefined') {
            onReady();
        } else {
            loadFallbackLeaflet(index + 1, onReady, onFail);
        }
    };
    script.onerror = function () {
        loadFallbackLeaflet(index + 1, onReady, onFail);
    };
    document.body.appendChild(script);
}

function initDetailMap(mapElement, dataLokasiElement) {
    const rawData = JSON.parse(dataLokasiElement.textContent);
    const items = Array.isArray(rawData) ? rawData : [rawData];
    const validItems = items
        .map((item) => ({
            ...item,
            latitude: Number(item.latitude),
            longitude: Number(item.longitude),
        }))
        .filter((item) => Number.isFinite(item.latitude) && Number.isFinite(item.longitude));

    if (validItems.length === 0) {
        mapElement.textContent = 'Koordinat lokasi kafe tidak tersedia.';
        return;
    }

    const first = validItems[0];
    const detailMap = createBaseMap('map', first.latitude, first.longitude, 16);

    validItems.forEach((item, index) => {
        const marker = L.marker([item.latitude, item.longitude])
            .addTo(detailMap)
            .bindPopup(createPopupContent(item.name, item.address));

        if (index === 0) {
            marker.openPopup();
        }
    });
}

function initDeviceLocationSection(locationElement, mapElement, hasDetailData) {
    let deviceMap = null;
    let deviceMarker = null;

    if (mapElement && !hasDetailData && typeof L !== 'undefined') {
        deviceMap = createBaseMap('map', -7.7956, 110.3695, 13);
    }

    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            function (position) {
                const latitude = position.coords.latitude;
                const longitude = position.coords.longitude;
                locationElement.textContent = `Lokasi Anda: ${latitude.toFixed(6)}, ${longitude.toFixed(6)}`;

                if (deviceMap) {
                    deviceMap.setView([latitude, longitude], 16);
                    if (deviceMarker) {
                        deviceMarker.setLatLng([latitude, longitude]);
                    } else {
                        deviceMarker = L.marker([latitude, longitude]).addTo(deviceMap);
                    }
                    deviceMarker
                        .bindPopup(
                            createPopupContent(
                                'Lokasi Anda Saat Ini',
                                `${latitude.toFixed(6)}, ${longitude.toFixed(6)}`
                            )
                        )
                        .openPopup();
                }
            },
            function (error) {
                if (error.code === error.PERMISSION_DENIED) {
                    locationElement.textContent = 'Izin lokasi ditolak. Aktifkan izin lokasi di browser Anda.';
                } else {
                    locationElement.textContent = 'Gagal mendapatkan lokasi.';
                }
            },
            {
                enableHighAccuracy: true,
                timeout: 10000,
                maximumAge: 0,
            }
        );
    } else {
        locationElement.textContent = 'Geolokasi tidak didukung oleh browser ini.';
    }
}

function initSortNearestButton() {
    const sortNearestBtn = document.getElementById('btn-sort-nearest');
    const sortStatusEl = document.getElementById('sort-status');
    const filterForm = document.getElementById('filter-form');
    const sortSelect = document.getElementById('sort-select');

    if (filterForm && sortSelect) {
        filterForm.addEventListener('submit', function (event) {
            if (sortSelect.value !== 'nearest') {
                return;
            }

            const hasLat = Boolean(filterForm.querySelector('input[name="lat"]'));
            const hasLng = Boolean(filterForm.querySelector('input[name="lng"]'));
            if (hasLat && hasLng) {
                return;
            }

            event.preventDefault();

            if (!navigator.geolocation) {
                if (sortStatusEl) {
                    sortStatusEl.textContent = 'Geolokasi tidak didukung oleh browser ini.';
                }
                return;
            }

            const submitBtn = filterForm.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.disabled = true;
            }
            if (sortStatusEl) {
                sortStatusEl.textContent = 'Mengambil lokasi Anda...';
            }

            navigator.geolocation.getCurrentPosition(
                function (position) {
                    const params = new URLSearchParams();
                    new FormData(filterForm).forEach(function (value, key) {
                        params.append(key, value);
                    });
                    params.set('lat', position.coords.latitude);
                    params.set('lng', position.coords.longitude);
                    params.set('sort', 'nearest');
                    window.location.href = `${filterForm.action}?${params.toString()}`;
                },
                function (error) {
                    if (submitBtn) {
                        submitBtn.disabled = false;
                    }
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

    if (!sortNearestBtn) {
        return;
    }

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

function initKopiSekitar() {
    const mapElement = document.getElementById('map');
    const dataLokasiElement = document.getElementById('data-lokasi');
    const locationElement = document.getElementById('location');

    initSortNearestButton();
    initSortRatingButton();

    if (!mapElement) {
        if (locationElement) {
            initDeviceLocationSection(locationElement, null, false);
        }
        return;
    }

    loadFallbackLeaflet(
        0,
        function () {
            if (dataLokasiElement) {
                initDetailMap(mapElement, dataLokasiElement);
            }
            if (locationElement) {
                initDeviceLocationSection(locationElement, mapElement, Boolean(dataLokasiElement));
            }
        },
        function () {
            mapElement.textContent = 'Gagal memuat library peta (Leaflet). Pastikan koneksi internet aktif dan coba muat ulang halaman.';
            if (locationElement) {
                initDeviceLocationSection(locationElement, null, Boolean(dataLokasiElement));
            }
        }
    );
}

if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initKopiSekitar);
} else {
    initKopiSekitar();
}

function initSortRatingButton() {
    const sortRatingBtn = document.getElementById('btn-urut-rating');
    const wadahCafe = document.getElementById('daftar-cafe');
    const sortStatusEl = document.getElementById('sort-status');

    if (!sortRatingBtn || !wadahCafe) {
        return;
    }

    sortRatingBtn.addEventListener('click', function () {
        const daftarKartu = Array.from(wadahCafe.getElementsByClassName('kartu-cafe'));

        if (daftarKartu.length === 0) {
            return;
        }

        // Urutkan dari rating terbesar ke terkecil (b - a)
        daftarKartu.sort((a, b) => {
            const ratingA = parseFloat((a.getAttribute('data-rating') || '0').replace(',', '.')) || 0;
            const ratingB = parseFloat((b.getAttribute('data-rating') || '0').replace(',', '.')) || 0;
            return ratingB - ratingA;
        });

        // Masukkan kembali kartu yang sudah terurut ke dalam wadah
        const fragment = document.createDocumentFragment();
        daftarKartu.forEach(kartu => fragment.appendChild(kartu));
        wadahCafe.appendChild(fragment);

        if (sortStatusEl) {
            sortStatusEl.textContent = 'Diurutkan dari rating tertinggi ke terendah.';
        }
    });
}