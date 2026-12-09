import flet as ft
from logika import (
    SATUAN,
    TARIF_PLN,
    SPESIFIKASI_BATERAI,
    ambil_angka,
    hitung_plts,
)


def format_rupiah(nominal: float) -> str:
    return f"Rp {nominal:,.0f}".replace(",", ".")


def format_desimal(nilai: float, digit: int = 2) -> str:
    return f"{nilai:,.{digit}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def halaman(page: ft.Page):
    page.title = "Perancang PLTS Atap (Solar Home System Planner)"
    page.bgcolor = "#F4F6F9"
    page.scroll = ft.ScrollMode.AUTO
    page.padding = 0

    # State daftar peralatan listrik rumah tangga
    daftar_beban: list[dict] = [
        {"nama": "Lampu LED (6 unit)", "daya": 15.0, "satuan": "W", "jumlah": 6, "jam": 10.0},
        {"nama": "Kulkas", "daya": 120.0, "satuan": "W", "jumlah": 1, "jam": 16.0},
        {"nama": "AC 1/2 PK", "daya": 400.0, "satuan": "W", "jumlah": 1, "jam": 5.0},
        {"nama": "Laptop & Wi-Fi", "daya": 80.0, "satuan": "W", "jumlah": 1, "jam": 8.25},
    ]

    # --- Komponen Input Tambah Peralatan ---
    input_nama = ft.TextField(label="Nama Peralatan", hint_text="Misal: Kipas Angin", expand=3, dense=True)
    input_daya = ft.TextField(label="Daya", hint_text="50", expand=2, dense=True)
    dropdown_satuan = ft.Dropdown(
        label="Satuan",
        value="W",
        options=[ft.DropdownOption(key=s, text=s) for s in SATUAN["Daya"].keys()],
        width=90,
        dense=True,
    )
    input_jumlah = ft.TextField(label="Unit", value="1", width=75, dense=True)
    input_jam = ft.TextField(label="Jam/Hari", hint_text="6", width=95, dense=True)

    kolom_daftar_beban = ft.Column(spacing=6)
    teks_pesan_error = ft.Text("", color="#C62828", weight=ft.FontWeight.W_600, size=13)

    # --- Komponen Output Hasil ---
    val_kebutuhan = ft.Text("5,48 kWh/hari", size=18, weight=ft.FontWeight.BOLD, color="#00695C")
    val_panel = ft.Text("4 Unit (550 Wp)", size=18, weight=ft.FontWeight.BOLD, color="#E65100")
    val_baterai = ft.Text("350 Ah (24 V)", size=18, weight=ft.FontWeight.BOLD, color="#00695C")
    val_inverter = ft.Text("1.500 W / 100 A", size=18, weight=ft.FontWeight.BOLD, color="#E65100")

    bar_produksi = ft.Container(width=260, height=24, bgcolor="#00897B", border_radius=4)
    label_produksi = ft.Text("6,86 kWh", weight=ft.FontWeight.BOLD, size=13)
    bar_konsumsi = ft.Container(width=208, height=24, bgcolor="#EF6C00", border_radius=4)
    label_konsumsi = ft.Text("5,48 kWh", weight=ft.FontWeight.BOLD, size=13)
    status_neraca = ft.Text(
        "Status: Surplus energi harian +1,38 kWh (Sistem aman & optimal)",
        size=12,
        color="#2E7D32",
        weight=ft.FontWeight.W_500,
    )

    val_ekonomi = ft.Text(
        "Estimasi Biaya: Rp 29.700.000  |  Balik Modal: 8,6 Tahun",
        size=15,
        weight=ft.FontWeight.BOLD,
        color="#004D40",
    )
    val_hemat_bulan = ft.Text(
        "Estimasi penghematan tagihan PLN: Rp 297.500 / bulan",
        size=12,
        color="#37474F",
    )

    # --- Input Parameter Sistem & Lokasi ---
    input_psh = ft.TextField(label="Jam Sinar Matahari (PSH / hari)", value="4,8", expand=1, dense=True)
    input_otonomi = ft.TextField(label="Hari Otonomi Baterai (hari)", value="1", expand=1, dense=True)
    dropdown_panel = ft.Dropdown(
        label="Kapasitas Panel",
        value="550",
        options=[
            ft.DropdownOption(key="450", text="450 Wp Monocrystalline"),
            ft.DropdownOption(key="550", text="550 Wp Monocrystalline"),
        ],
        expand=1,
        dense=True,
    )
    dropdown_tegangan = ft.Dropdown(
        label="Tegangan Sistem DC",
        value="24",
        options=[
            ft.DropdownOption(key="12", text="12 V DC"),
            ft.DropdownOption(key="24", text="24 V DC"),
            ft.DropdownOption(key="48", text="48 V DC"),
        ],
        expand=1,
        dense=True,
    )
    dropdown_baterai = ft.Dropdown(
        label="Jenis Baterai",
        value="LiFePO4 (DoD 80%)",
        options=[ft.DropdownOption(key=k, text=k) for k in SPESIFIKASI_BATERAI.keys()],
        expand=1,
        dense=True,
    )
    dropdown_tarif = ft.Dropdown(
        label="Golongan Tarif PLN",
        value="R-1 1.300–2.200 VA (Rp 1.444,70/kWh)",
        options=[ft.DropdownOption(key=k, text=k) for k in TARIF_PLN.keys()],
        expand=1,
        dense=True,
    )

    def render_daftar_beban():
        kolom_daftar_beban.controls.clear()
        if not daftar_beban:
            kolom_daftar_beban.controls.append(
                ft.Text("Belum ada peralatan ditambahkan.", italic=True, color="#78909C", size=13)
            )
        for idx, item in enumerate(daftar_beban):
            total_w = item["daya"] * item["jumlah"]
            baris = ft.Container(
                bgcolor="#F8FAFC",
                border=ft.Border.all(1, "#E2E8F0"),
                border_radius=8,
                padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                content=ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Column(
                            spacing=2,
                            controls=[
                                ft.Text(item["nama"], weight=ft.FontWeight.W_600, size=13),
                                ft.Text(
                                    f"{item['jumlah']} unit × {format_desimal(item['daya'], 0)} {item['satuan']} × {format_desimal(item['jam'], 1)} jam/hari",
                                    size=11,
                                    color="#64748B",
                                ),
                            ],
                        ),
                        ft.Row(
                            spacing=8,
                            controls=[
                                ft.Text(
                                    f"{format_desimal(total_w, 0)} {item['satuan']}",
                                    weight=ft.FontWeight.BOLD,
                                    size=13,
                                    color="#0F172A",
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.DELETE_OUTLINE,
                                    icon_color="#D32F2F",
                                    icon_size=18,
                                    tooltip="Hapus peralatan",
                                    on_click=lambda e, i=idx: hapus_beban(i),
                                ),
                            ],
                        ),
                    ],
                ),
            )
            kolom_daftar_beban.controls.append(baris)

    def hapus_beban(indeks: int):
        daftar_beban.pop(indeks)
        render_daftar_beban()
        page.update()

    def tambah_beban(e):
        teks_pesan_error.value = ""
        try:
            nama = input_nama.value.strip()
            if not nama:
                raise ValueError("Nama peralatan tidak boleh kosong.")
            daya = ambil_angka(input_daya.value, "Daya peralatan")
            jumlah = int(ambil_angka(input_jumlah.value, "Jumlah unit"))
            jam = ambil_angka(input_jam.value, "Lama pemakaian (jam)")
            if jam > 24:
                raise ValueError("Lama pemakaian maksimal 24 jam/hari.")

            daftar_beban.append(
                {
                    "nama": f"{nama} ({jumlah} unit)" if jumlah > 1 else nama,
                    "daya": daya,
                    "satuan": dropdown_satuan.value,
                    "jumlah": jumlah,
                    "jam": jam,
                }
            )
            input_nama.value = ""
            input_daya.value = ""
            input_jumlah.value = "1"
            input_jam.value = ""
            render_daftar_beban()
        except ValueError as err:
            teks_pesan_error.value = f"Input tidak valid: {err}"
        page.update()

    def tombol_hitung(e):
        teks_pesan_error.value = ""
        try:
            hasil = hitung_plts(
                daftar_beban=daftar_beban,
                teks_psh=input_psh.value,
                teks_otonomi=input_otonomi.value,
                kapasitas_panel_wp=int(dropdown_panel.value),
                tegangan_dc=int(dropdown_tegangan.value),
                jenis_baterai=dropdown_baterai.value,
                golongan_tarif=dropdown_tarif.value,
            )

            val_kebutuhan.value = f"{format_desimal(hasil['kebutuhan_kwh_hari'])} kWh/hari"
            val_panel.value = f"{hasil['jumlah_panel']} Unit ({hasil['kapasitas_panel_wp']} Wp)"
            val_baterai.value = f"{hasil['kapasitas_baterai_ah']} Ah ({hasil['tegangan_dc']} V)"
            val_inverter.value = f"{hasil['ukuran_inverter_w']:,.0f} W / {hasil['arus_mppt_a']} A".replace(",", ".")

            maks_kwh = max(hasil["produksi_kwh_hari"], hasil["kebutuhan_kwh_hari"], 0.1)
            bar_produksi.width = max(24, int((hasil["produksi_kwh_hari"] / maks_kwh) * 280))
            bar_konsumsi.width = max(24, int((hasil["kebutuhan_kwh_hari"] / maks_kwh) * 280))
            label_produksi.value = f"{format_desimal(hasil['produksi_kwh_hari'])} kWh"
            label_konsumsi.value = f"{format_desimal(hasil['kebutuhan_kwh_hari'])} kWh"

            selisih = hasil["produksi_kwh_hari"] - hasil["kebutuhan_kwh_hari"]
            status_neraca.value = (
                f"Status: Surplus energi harian +{format_desimal(selisih)} kWh (Sistem aman & optimal)"
            )

            val_ekonomi.value = (
                f"Estimasi Biaya: {format_rupiah(hasil['total_biaya'])}  |  "
                f"Balik Modal: {format_desimal(hasil['balik_modal_tahun'], 1)} Tahun"
            )
            val_hemat_bulan.value = (
                f"Estimasi penghematan tagihan PLN: {format_rupiah(hasil['hemat_per_bulan'])} / bulan"
            )
        except ValueError as err:
            teks_pesan_error.value = f"Input tidak valid: {err}"
        page.update()

    def buat_kartu_metrik(judul: str, kontrol_nilai: ft.Text, bg_warna: str, border_warna: str, ikon):
        return ft.Container(
            expand=1,
            bgcolor=bg_warna,
            border=ft.Border.all(1, border_warna),
            border_radius=10,
            padding=14,
            content=ft.Row(
                spacing=12,
                controls=[
                    ft.Icon(ikon, color="#00695C" if "E0F2F1" in bg_warna else "#EF6C00", size=28),
                    ft.Column(
                        spacing=2,
                        controls=[
                            ft.Text(judul, size=12, color="#455A64"),
                            kontrol_nilai,
                        ],
                    ),
                ],
            ),
        )

    # Header Aplikasi Web
    header = ft.Container(
        bgcolor="#0F766E",
        padding=ft.Padding.symmetric(horizontal=28, vertical=18),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Row(
                    spacing=12,
                    controls=[
                        ft.Icon(ft.Icons.SOLAR_POWER, color="#FFFFFF", size=30),
                        ft.Text(
                            "Perancang PLTS Atap (Solar Home System Planner)",
                            size=20,
                            weight=ft.FontWeight.BOLD,
                            color="#FFFFFF",
                        ),
                    ],
                ),
                ft.Text(
                    "Teknik Elektro • Pemrograman Untuk Pemecahan Masalah",
                    size=13,
                    color="#CCFBF1",
                ),
            ],
        ),
    )

    # Kolom Kiri: Input Beban & Parameter Lokasi
    kartu_kiri = ft.Container(
        expand=1,
        bgcolor="#FFFFFF",
        border_radius=12,
        padding=20,
        border=ft.Border.all(1, "#E2E8F0"),
        content=ft.Column(
            spacing=14,
            controls=[
                ft.Text("Input Beban & Parameter Lokasi", size=17, weight=ft.FontWeight.BOLD, color="#0F172A"),
                ft.Row(
                    spacing=8,
                    controls=[
                        input_nama,
                        input_daya,
                        dropdown_satuan,
                        input_jumlah,
                        input_jam,
                        ft.IconButton(
                            icon=ft.Icons.ADD_CIRCLE,
                            icon_color="#0F766E",
                            icon_size=30,
                            tooltip="Tambah ke daftar beban",
                            on_click=tambah_beban,
                        ),
                    ],
                ),
                kolom_daftar_beban,
                ft.Divider(height=1, color="#E2E8F0"),
                ft.Text("Parameter Lokasi & Sistem", size=14, weight=ft.FontWeight.BOLD, color="#1E293B"),
                ft.Row(spacing=10, controls=[input_psh, input_otonomi]),
                ft.Row(spacing=10, controls=[dropdown_panel, dropdown_tegangan]),
                ft.Row(spacing=10, controls=[dropdown_baterai, dropdown_tarif]),
                teks_pesan_error,
                ft.Button(
                    content="Hitung Rancangan PLTS",
                    icon=ft.Icons.CALCULATE,
                    bgcolor="#0F766E",
                    color="#FFFFFF",
                    height=46,
                    width=float("inf"),
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
                    on_click=tombol_hitung,
                ),
            ],
        ),
    )

    # Kolom Kanan: Output Rekomendasi & Grafik
    kartu_kanan = ft.Container(
        expand=1,
        bgcolor="#FFFFFF",
        border_radius=12,
        padding=20,
        border=ft.Border.all(1, "#E2E8F0"),
        content=ft.Column(
            spacing=14,
            controls=[
                ft.Text("Hasil Rekomendasi Sistem PLTS", size=17, weight=ft.FontWeight.BOLD, color="#0F172A"),
                ft.Row(
                    spacing=12,
                    controls=[
                        buat_kartu_metrik("Kebutuhan Energi", val_kebutuhan, "#E0F2F1", "#B2DFDB", ft.Icons.BOLT),
                        buat_kartu_metrik("Panel Surya", val_panel, "#FFF8E1", "#FFE082", ft.Icons.GRID_VIEW),
                    ],
                ),
                ft.Row(
                    spacing=12,
                    controls=[
                        buat_kartu_metrik("Kapasitas Baterai", val_baterai, "#E0F2F1", "#B2DFDB", ft.Icons.BATTERY_CHARGING_FULL),
                        buat_kartu_metrik("Inverter & MPPT", val_inverter, "#FFF8E1", "#FFE082", ft.Icons.SETTINGS_INPUT_COMPONENT),
                    ],
                ),
                ft.Container(
                    bgcolor="#F8FAFC",
                    border=ft.Border.all(1, "#E2E8F0"),
                    border_radius=10,
                    padding=16,
                    content=ft.Column(
                        spacing=10,
                        controls=[
                            ft.Text("Produksi PLTS vs Konsumsi Harian", size=14, weight=ft.FontWeight.BOLD, color="#1E293B"),
                            ft.Row(
                                spacing=10,
                                controls=[
                                    ft.Container(width=75, content=ft.Text("Produksi", size=13, color="#475569")),
                                    bar_produksi,
                                    label_produksi,
                                ],
                            ),
                            ft.Row(
                                spacing=10,
                                controls=[
                                    ft.Container(width=75, content=ft.Text("Konsumsi", size=13, color="#475569")),
                                    bar_konsumsi,
                                    label_konsumsi,
                                ],
                            ),
                            status_neraca,
                        ],
                    ),
                ),
                ft.Container(
                    bgcolor="#E0F2F1",
                    border=ft.Border.all(1, "#80CBC4"),
                    border_radius=10,
                    padding=16,
                    content=ft.Column(
                        spacing=4,
                        controls=[
                            ft.Row(
                                spacing=10,
                                controls=[
                                    ft.Icon(ft.Icons.SAVINGS, color="#00695C", size=24),
                                    val_ekonomi,
                                ],
                            ),
                            val_hemat_bulan,
                        ],
                    ),
                ),
            ],
        ),
    )

    render_daftar_beban()
    page.add(
        header,
        ft.Container(
            padding=24,
            content=ft.ResponsiveRow(
                spacing=20,
                run_spacing=20,
                controls=[
                    ft.Container(col={"sm": 12, "lg": 6}, content=kartu_kiri),
                    ft.Container(col={"sm": 12, "lg": 6}, content=kartu_kanan),
                ],
            ),
        ),
    )