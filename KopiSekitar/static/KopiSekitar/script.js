const locationElement = document.getElementById('location');

if (navigator.geolocation) {
    navigator.geolocation.getCurrentPosition(function(position) {
        const latitude = position.coords.latitude;
        const longitude = position.coords.longitude;
        locationElement.textContent = `Lokasi Anda: ${latitude}, ${longitude}`;
    }, function(error) {
        locationElement.textContent = "Gagal mendapatkan lokasi.";
    });
} else {
    locationElement.textContent = "Geolokasi tidak didukung oleh browser ini.";
}