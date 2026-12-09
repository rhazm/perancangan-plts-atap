import math

# Kamus satuan dasar (dipertahankan & dikembangkan dari referensi)
SATUAN = {
    "Daya": {
        "W": 1.0,
        "kW": 1000.0,
    },
    "Energi": {
        "Wh": 1.0,
        "kWh": 1000.0,
    },
}

# Referensi spesifikasi teknis & tarif listrik PLN (2026)
TARIF_PLN = {
    "R-1 1.300–2.200 VA (Rp 1.444,70/kWh)": 1444.70,
    "R-2 3.500–5.500 VA (Rp 1.699,53/kWh)": 1699.53,
    "R-1 900 VA Nonsubsidi (Rp 1.352,00/kWh)": 1352.00,
}

SPESIFIKASI_BATERAI = {
    "LiFePO4 (DoD 80%)": {"dod": 0.80, "harga_per_kwh": 2150000},
    "VRLA / Gel (DoD 50%)": {"dod": 0.50, "harga_per_kwh": 1650000},
}

HARGA_PANEL_PER_WP = 5200       # Rp/Wp (termasuk mounting & kabel PV)
HARGA_INVERTER_MPPT = 6800000   # Paket hybrid inverter + MPPT + instalasi
PERFORMANCE_RATIO = 0.65        # Faktor efisiensi keseluruhan sistem (rugi kabel, suhu, inverter)


def ambil_angka(teks: str, nama_field: str = "Nilai", boleh_nol: bool = False) -> float:
    """Validasi input teks menjadi float positif (melempar ValueError jika tidak valid)."""
    bersih = str(teks).strip().replace(",", ".")
    if not bersih:
        raise ValueError(f"{nama_field} tidak boleh kosong.")
    try:
        angka = float(bersih)
    except ValueError:
        raise ValueError(f"{nama_field} harus berupa angka.")

    if math.isnan(angka) or math.isinf(angka):
        raise ValueError(f"{nama_field} tidak valid.")
    if boleh_nol and angka < 0:
        raise ValueError(f"{nama_field} tidak boleh negatif.")
    if not boleh_nol and angka <= 0:
        raise ValueError(f"{nama_field} harus lebih besar dari nol.")
    return angka


def konversi(angka: float, kategori: str, dari: str, ke: str) -> float:
    """Mengonversi besaran listrik menggunakan satuan dasar sebagai perantara."""
    faktor_asal = SATUAN[kategori][dari]
    faktor_tujuan = SATUAN[kategori][ke]
    return angka * faktor_asal / faktor_tujuan


def bulatkan_ke_kelipatan(nilai: float, kelipatan: int) -> int:
    """Membulatkan ukuran komponen ke atas sesuai standar kapasitas di pasaran."""
    return int(math.ceil(nilai / kelipatan) * kelipatan)


def hitung_plts(
    daftar_beban: list[dict],
    teks_psh: str,
    teks_otonomi: str,
    kapasitas_panel_wp: int,
    tegangan_dc: int,
    jenis_baterai: str,
    golongan_tarif: str,
) -> dict:
    """Menghitung kebutuhan komponen teknis, estimasi biaya, dan ROI sistem PLTS Atap."""
    if not daftar_beban:
        raise ValueError("Daftar peralatan listrik masih kosong. Tambahkan minimal 1 beban.")

    psh = ambil_angka(teks_psh, "Jam sinar matahari (PSH)")
    if psh > 12:
        raise ValueError("Jam sinar matahari (PSH) harian maksimal 12 jam.")

    hari_otonomi = ambil_angka(teks_otonomi, "Hari otonomi baterai")
    if hari_otonomi > 7:
        raise ValueError("Hari otonomi baterai maksimal 7 hari untuk skala rumah tangga.")

    total_daya_w = 0.0
    total_energi_wh = 0.0

    for item in daftar_beban:
        daya_w = konversi(item["daya"], "Daya", item["satuan"], "W")
        daya_total_item = daya_w * item["jumlah"]
        energi_item_wh = daya_total_item * item["jam"]

        total_daya_w += daya_total_item
        total_energi_wh += energi_item_wh

    kebutuhan_kwh_hari = konversi(total_energi_wh, "Energi", "Wh", "kWh")

    # 1. Perhitungan Panel Surya
    kapasitas_kwp_dibutuhkan = kebutuhan_kwh_hari / (psh * PERFORMANCE_RATIO)
    jumlah_panel = max(1, math.ceil((kapasitas_kwp_dibutuhkan * 1000.0) / kapasitas_panel_wp))
    total_wp_terpasang = jumlah_panel * kapasitas_panel_wp
    total_kwp_terpasang = total_wp_terpasang / 1000.0
    produksi_kwh_hari = total_kwp_terpasang * psh * PERFORMANCE_RATIO

    # 2. Perhitungan Bank Baterai (Ah)
    spek_bat = SPESIFIKASI_BATERAI[jenis_baterai]
    dod = spek_bat["dod"]
    efisiensi_sistem_dc = 0.82
    ah_mentah = (total_energi_wh * hari_otonomi) / (tegangan_dc * dod * efisiensi_sistem_dc)
    kapasitas_baterai_ah = bulatkan_ke_kelipatan(ah_mentah, 50)
    kapasitas_baterai_kwh = (kapasitas_baterai_ah * tegangan_dc) / 1000.0

    # 3. Ukuran Inverter & MPPT Charge Controller
    # Faktor lonjakan (surge factor) 2.0x untuk beban induktif (kulkas/AC)
    ukuran_inverter_w = bulatkan_ke_kelipatan(total_daya_w * 2.0, 500)
    arus_mppt_a = bulatkan_ke_kelipatan((total_wp_terpasang / tegangan_dc) * 1.1, 20)

    # 4. Estimasi Biaya (RAB) & Balik Modal (ROI)
    biaya_panel = total_wp_terpasang * HARGA_PANEL_PER_WP
    biaya_baterai = kapasitas_baterai_kwh * spek_bat["harga_per_kwh"]
    total_biaya = int(round((biaya_panel + biaya_baterai + HARGA_INVERTER_MPPT) / 100000) * 100000)

    tarif_rp = TARIF_PLN[golongan_tarif]
    energi_termanfaatkan = min(produksi_kwh_hari, kebutuhan_kwh_hari * 1.25)
    hemat_per_bulan = energi_termanfaatkan * 30 * tarif_rp
    hemat_per_tahun = energi_termanfaatkan * 365 * tarif_rp
    balik_modal_tahun = total_biaya / hemat_per_tahun if hemat_per_tahun > 0 else 0.0

    return {
        "total_daya_w": total_daya_w,
        "kebutuhan_kwh_hari": kebutuhan_kwh_hari,
        "produksi_kwh_hari": produksi_kwh_hari,
        "jumlah_panel": jumlah_panel,
        "kapasitas_panel_wp": kapasitas_panel_wp,
        "total_kwp": total_kwp_terpasang,
        "kapasitas_baterai_ah": kapasitas_baterai_ah,
        "tegangan_dc": tegangan_dc,
        "ukuran_inverter_w": ukuran_inverter_w,
        "arus_mppt_a": arus_mppt_a,
        "total_biaya": total_biaya,
        "hemat_per_bulan": hemat_per_bulan,
        "balik_modal_tahun": balik_modal_tahun,
    }