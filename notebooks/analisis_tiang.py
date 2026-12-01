# Analisis sederhana fondasi tiang kelompok - B2
# Nama : Tengku Fajar Ramadhan
# NIM  : D1011231042

import csv
import math
from pathlib import Path

import matplotlib.pyplot as plt

NAMA = "Tengku Fajar Ramadhan"
NIM = "D1011231042"
TEMA = "B - Rekayasa Geoteknik"
KASUS = "B2 - Fondasi Tiang Kelompok"

# Digit NIM diambil dari bagian angka paling belakang.
N1 = int(NIM[-1])
N2 = int(NIM[-2])
N12 = int(NIM[-2:])

# Ketentuan khusus jika digit bernilai nol.
if N1 == 0:
    N1 = 5
if N2 == 0:
    N2 = 4
if N12 < 10:
    N12 += 10

# Parameter dasar dari soal.
D_cm = 30 + (N1 * 2)
s_cm = (2.5 * D_cm) + (N2 * 2)
D = D_cm / 100       # meter
s = s_cm / 100       # meter

# Konversi kg/cm2 ke kN/m2.
KONVERSI = 98.0665
FAKTOR_IZIN = 3.0

# Asumsi pendekatan untuk contoh analisis pembelajaran.
# alpha_s dipakai untuk perkiraan gesekan selimut dari qc.
# Nk dipakai untuk pendekatan cu dari qc rata-rata.
ALPHA_S = 0.01
NK = 15.0
NC = 9.0


def baca_data(nama_file):
    """Membaca data sondir yang tersimpan di folder data."""
    data = []
    with open(nama_file, "r", encoding="utf-8-sig") as file:
        baris_data = [baris for baris in file if not baris.startswith("#")]
    pembaca = csv.DictReader(baris_data)

    for baris in pembaca:
        data.append({
            "z": float(baris["Depth_m"]),
            "qc": float(baris["qc_base_kg_cm2"]) * (1 + N12 / 500),
            "qt": float(baris["qt_base_kg_cm2"]) * (1 + N1 / 100)
        })
    return data


def hitung_efisiensi(jumlah_baris, jumlah_kolom):
    """Efisiensi kelompok tiang dengan rumus Converse-Labarre."""
    sudut = math.degrees(math.atan(D / s))
    pembilang = sudut * (
        (jumlah_baris - 1) * jumlah_kolom
        + (jumlah_kolom - 1) * jumlah_baris
    )
    penyebut = 90 * jumlah_baris * jumlah_kolom
    return max(0, 1 - pembilang / penyebut)


def hitung_per_kedalaman(data, jumlah_baris, jumlah_kolom):
    jumlah_tiang = jumlah_baris * jumlah_kolom
    eta = hitung_efisiensi(jumlah_baris, jumlah_kolom)

    hasil = []
    luas_ujung = math.pi * D**2 / 4
    keliling = math.pi * D

    for i in range(1, len(data)):
        z = data[i]["z"]
        dz = data[i]["z"] - data[i - 1]["z"]

        # Rata-rata qc pada interval yang sudah ditembus.
        qc_rata = (data[i]["qc"] + data[i - 1]["qc"]) / 2
        qt_ujung = data[i]["qt"]

        qc_kpa = qc_rata * KONVERSI
        qt_kpa = qt_ujung * KONVERSI

        # Kapasitas ujung dan gesekan selimut tiang tunggal.
        Qp = qt_kpa * luas_ujung
        Qs = ALPHA_S * qc_kpa * keliling * dz

        # Akumulasi gesekan selimut dari permukaan sampai ujung tiang.
        if i == 1:
            Qs_total = Qs
        else:
            Qs_total += Qs

        Qult_tunggal = Qp + Qs_total
        Qall = Qult_tunggal / FAKTOR_IZIN

        # Pemeriksaan keruntuhan blok pada tanah kohesif.
        cu = qc_kpa / NK
        panjang_blok = (jumlah_kolom - 1) * s + D
        lebar_blok = (jumlah_baris - 1) * s + D
        keliling_blok = 2 * (panjang_blok + lebar_blok)
        luas_blok = panjang_blok * lebar_blok

        Qblok_ult = (
            keliling_blok * z * cu
            + NC * cu * luas_blok
        )
        Qblok_all = Qblok_ult / FAKTOR_IZIN

        kapasitas_kelompok = eta * jumlah_tiang * Qall
        Qgroup = min(kapasitas_kelompok, Qblok_all)

        hasil.append({
            "kedalaman": z,
            "Qp": Qp,
            "Qs": Qs_total,
            "Qall": Qall,
            "eta": eta,
            "Qblok_all": Qblok_all,
            "Qgroup": Qgroup,
            "kontrol": "Blok" if Qblok_all < kapasitas_kelompok else "Efisiensi tiang"
        })

    return hasil


def simpan_hasil(hasil_22, hasil_23, folder_output):
    folder_output.mkdir(parents=True, exist_ok=True)
    file_hasil = folder_output / "hasil_perhitungan.csv"

    with open(file_hasil, "w", newline="", encoding="utf-8") as file:
        kolom = [
            "kedalaman", "Qall_22", "Qgroup_22",
            "Qall_23", "Qgroup_23", "kontrol_22", "kontrol_23"
        ]
        tulis = csv.DictWriter(file, fieldnames=kolom)
        tulis.writeheader()

        for a, b in zip(hasil_22, hasil_23):
            tulis.writerow({
                "kedalaman": a["kedalaman"],
                "Qall_22": a["Qall"],
                "Qgroup_22": a["Qgroup"],
                "Qall_23": b["Qall"],
                "Qgroup_23": b["Qgroup"],
                "kontrol_22": a["kontrol"],
                "kontrol_23": b["kontrol"]
            })

    plt.figure(figsize=(9, 5.5))
    plt.plot(
        [x["kedalaman"] for x in hasil_22],
        [x["Qgroup"] for x in hasil_22],
        label="Kelompok 2 x 2 (4 tiang)"
    )
    plt.plot(
        [x["kedalaman"] for x in hasil_23],
        [x["Qgroup"] for x in hasil_23],
        label="Kelompok 2 x 3 (6 tiang)"
    )
    plt.xlabel("Kedalaman penetrasi (m)")
    plt.ylabel("Kapasitas izin kelompok (kN)")
    plt.title("Perbandingan Kapasitas Kelompok Tiang")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(folder_output / "grafik_kapasitas_tiang.png", dpi=200)
    plt.close()


def tampilkan_ringkasan(hasil_22, hasil_23):
    a = hasil_22[-1]
    b = hasil_23[-1]

    print("\nHASIL ANALISIS TIANG KELOMPOK")
    print("-" * 45)
    print("Nama :", NAMA)
    print("NIM  :", NIM)
    print(f"N1={N1}, N2={N2}, N12={N12}")
    print(f"Diameter tiang : {D_cm:.1f} cm")
    print(f"Spasi tiang    : {s_cm:.1f} cm")
    print("\nPada kedalaman data terakhir:")
    print(f"2 x 2 : eta={a['eta']:.3f}, Qall tiang={a['Qall']:.2f} kN")
    print(f"        Qblok izin={a['Qblok_all']:.2f} kN")
    print(f"        Qgroup={a['Qgroup']:.2f} kN ({a['kontrol']})")
    print(f"2 x 3 : eta={b['eta']:.3f}, Qall tiang={b['Qall']:.2f} kN")
    print(f"        Qblok izin={b['Qblok_all']:.2f} kN")
    print(f"        Qgroup={b['Qgroup']:.2f} kN ({b['kontrol']})")
    print("\nGrafik dan tabel tersimpan di folder output.")


def main():
    folder_proyek = Path(__file__).resolve().parent
    file_data = folder_proyek / "data" / "baseline_tema_2_sub_B2.csv"
    folder_output = folder_proyek / "output"

    try:
        data = baca_data(file_data)
        if len(data) < 2:
            print("Data sondir belum cukup untuk dihitung.")
            return

        hasil_22 = hitung_per_kedalaman(data, 2, 2)
        hasil_23 = hitung_per_kedalaman(data, 2, 3)

        simpan_hasil(hasil_22, hasil_23, folder_output)
        tampilkan_ringkasan(hasil_22, hasil_23)

    except FileNotFoundError:
        print("File CSV tidak ditemukan. Pastikan ada di folder data.")
    except (ValueError, KeyError) as error:
        print("Ada masalah pada isi CSV:", error)


if __name__ == "__main__":
    main()
