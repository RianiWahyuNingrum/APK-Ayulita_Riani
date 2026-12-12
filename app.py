
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Analisis Perilaku Konsumen | SAW & TOPSIS",
    page_icon="📊",
    layout="wide"
)

# ==================================================
# 1. DATA AWAL
# ==================================================

DATA_AWAL = {
    "Konsumen": [f"A{i}" for i in range(1, 21)],
    "C1_Kunjungan": [8, 5, 12, 3, 10, 7, 9, 4, 11, 6, 13, 5, 8, 14, 6, 10, 3, 12, 7, 9],
    "C2_Transaksi": [500000, 300000, 750000, 200000, 600000, 450000, 550000, 250000, 700000, 350000, 850000, 280000, 480000, 900000, 320000, 650000, 180000, 800000, 420000, 580000],
    "C3_Frekuensi": [10, 6, 15, 4, 12, 8, 11, 5, 14, 7, 16, 6, 9, 18, 7, 13, 3, 15, 8, 11],
    "C4_Recency": [5, 10, 2, 20, 7, 6, 4, 15, 3, 12, 1, 14, 8, 2, 11, 5, 25, 3, 9, 4]
}

DATA_AWAL = pd.DataFrame(DATA_AWAL)

DATA_AWAL["C5_RataRataTransaksi"] = (
    DATA_AWAL["C2_Transaksi"] /
    DATA_AWAL["C3_Frekuensi"]
).round(0)


# ==================================================
# 2. KRITERIA DAN JENIS KRITERIA
# ==================================================

NAMA_KRITERIA = {
    "C1_Kunjungan": "C1 - Kunjungan",
    "C2_Transaksi": "C2 - Total transaksi",
    "C3_Frekuensi": "C3 - Frekuensi",
    "C4_Recency": "C4 - Recency (hari)",
    "C5_RataRataTransaksi": "C5 - Rata-rata transaksi"
}

JENIS = {
    "C1_Kunjungan": "Benefit",
    "C2_Transaksi": "Benefit",
    "C3_Frekuensi": "Benefit",
    "C4_Recency": "Cost",
    "C5_RataRataTransaksi": "Benefit"
}

KOLOM = list(NAMA_KRITERIA.keys())


# ==================================================
# 3. HEADER DASHBOARD
# ==================================================

st.title("📊 Dashboard Analisis Perilaku Konsumen")

st.caption(
    "Sistem pendukung keputusan pemeringkatan konsumen "
    "menggunakan metode SAW dan TOPSIS."
)


# ==================================================
# 4. PENGATURAN SIDEBAR
# ==================================================

default_weights = {
    "C1_Kunjungan": 0.180,
    "C2_Transaksi": 0.315,
    "C3_Frekuensi": 0.270,
    "C4_Recency": 0.135,
    "C5_RataRataTransaksi": 0.100
}

with st.sidebar:

    st.header("Pengaturan Analisis")

    st.write(
        "Bobot awal mengikuti penyesuaian proporsional "
        "dari bobot C1-C4 dan penambahan C5."
    )

    st.caption(
        "Bobot efektif dinormalisasi otomatis "
        "agar total tepat 1,00."
    )

    raw_weights = {}

    for col in KOLOM:

        raw_weights[col] = st.number_input(
            NAMA_KRITERIA[col],
            min_value=0.0,
            max_value=1.0,
            value=float(default_weights[col]),
            step=0.01,
            format="%.3f",
            help=f"Jenis kriteria: {JENIS[col]}"
        )

    total_raw = sum(raw_weights.values())

    if total_raw <= 0:
        st.error("Jumlah bobot harus lebih besar dari 0.")
        st.stop()

    weights = {
        k: v / total_raw
        for k, v in raw_weights.items()
    }

    st.metric(
        "Total Bobot Efektif",
        f"{sum(weights.values()):.3f}"
    )

    st.divider()

    st.subheader("Data Konsumen")

    uploaded = st.file_uploader(
        "Unggah CSV (opsional)",
        type=["csv"]
    )

    st.caption(
        "CSV harus memiliki kolom Konsumen, C1_Kunjungan, "
        "C2_Transaksi, C3_Frekuensi, dan C4_Recency. "
        "C5 dihitung otomatis jika belum tersedia."
    )


# ==================================================
# 5. LOAD DAN VALIDASI DATA
# ==================================================

if uploaded is not None:

    try:
        df = pd.read_csv(uploaded)

    except Exception as exc:
        st.error(f"CSV tidak dapat dibaca: {exc}")
        st.stop()

else:
    df = DATA_AWAL.copy()


required = [
    "Konsumen",
    "C1_Kunjungan",
    "C2_Transaksi",
    "C3_Frekuensi",
    "C4_Recency"
]

missing = [
    c for c in required
    if c not in df.columns
]

if missing:
    st.error(
        "Kolom wajib tidak ditemukan: " +
        ", ".join(missing)
    )
    st.stop()

if df.empty:
    st.error("Data konsumen kosong.")
    st.stop()

for col in required[1:]:

    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

if df[required].isna().any().any():
    st.error(
        "Data memiliki nilai kosong atau non-angka "
        "pada kolom wajib. Periksa file CSV."
    )
    st.stop()

if df["Konsumen"].isna().any():
    st.error("Nama konsumen tidak boleh kosong.")
    st.stop()

if df["Konsumen"].duplicated().any():
    st.error("Nama konsumen tidak boleh duplikat.")
    st.stop()

if (df["C3_Frekuensi"] <= 0).any():
    st.error(
        "C3_Frekuensi harus lebih besar dari 0 "
        "agar C5 dapat dihitung."
    )
    st.stop()

if "C5_RataRataTransaksi" not in df.columns:

    df["C5_RataRataTransaksi"] = (
        df["C2_Transaksi"] /
        df["C3_Frekuensi"]
    ).round(0)

else:

    df["C5_RataRataTransaksi"] = pd.to_numeric(
        df["C5_RataRataTransaksi"],
        errors="coerce"
    )

    if df["C5_RataRataTransaksi"].isna().any():
        st.error(
            "Kolom C5_RataRataTransaksi "
            "mengandung nilai yang tidak valid."
        )
        st.stop()


# ==================================================
# 6. MATRIKS KEPUTUSAN
# ==================================================

X = df[KOLOM].to_numpy(dtype=float)

if not np.isfinite(X).all():
    st.error("Data mengandung nilai tidak valid.")
    st.stop()

if (X < 0).any():
    st.error("Nilai kriteria tidak boleh negatif.")
    st.stop()


# ==================================================
# 7. NORMALISASI SAW
# ==================================================

R = np.zeros_like(X, dtype=float)

for j, col in enumerate(KOLOM):

    if JENIS[col] == "Benefit":

        max_val = X[:, j].max()

        R[:, j] = (
            X[:, j] / max_val
            if max_val != 0 else 0
        )

    else:

        positive = X[:, j][X[:, j] > 0]

        if len(positive) == 0:
            st.error(
                f"Semua nilai {NAMA_KRITERIA[col]} "
                "bernilai 0; normalisasi cost tidak dapat dilakukan."
            )
            st.stop()

        min_val = positive.min()

        R[:, j] = np.divide(
            min_val,
            X[:, j],
            out=np.zeros(len(X)),
            where=X[:, j] > 0
        )


# ==================================================
# 8. PERHITUNGAN PERINGKAT AWAL SAW
# ==================================================

w_awal = np.array(
    [default_weights[c] for c in KOLOM],
    dtype=float
)

w_awal = w_awal / w_awal.sum()

nilai_saw_awal = R @ w_awal

peringkat_awal = pd.DataFrame({
    "Konsumen": df["Konsumen"],
    "Nilai_SAW_Awal": nilai_saw_awal
})

peringkat_awal = peringkat_awal.sort_values(
    "Nilai_SAW_Awal",
    ascending=False
).reset_index(drop=True)

peringkat_awal["Peringkat_Awal"] = np.arange(
    1, len(peringkat_awal) + 1
)


# ==================================================
# 9. PERHITUNGAN SAW TERBARU
# ==================================================

w = np.array([
    weights[c] for c in KOLOM
])

saw_values = R @ w

saw = pd.DataFrame({
    "Konsumen": df["Konsumen"],
    "Nilai_SAW": saw_values
})

saw = saw.sort_values(
    "Nilai_SAW",
    ascending=False
).reset_index(drop=True)

saw["Peringkat_SAW"] = np.arange(
    1, len(saw) + 1
)


# ==================================================
# 10. PERHITUNGAN TOPSIS
# ==================================================

denom = np.sqrt(
    (X ** 2).sum(axis=0)
)

N = np.divide(
    X,
    denom,
    out=np.zeros_like(X),
    where=denom != 0
)

Y = N * w

ideal_pos = np.zeros(Y.shape[1])
ideal_neg = np.zeros(Y.shape[1])

for j, col in enumerate(KOLOM):

    if JENIS[col] == "Benefit":

        ideal_pos[j] = Y[:, j].max()
        ideal_neg[j] = Y[:, j].min()

    else:

        ideal_pos[j] = Y[:, j].min()
        ideal_neg[j] = Y[:, j].max()


d_pos = np.sqrt(
    ((Y - ideal_pos) ** 2).sum(axis=1)
)

d_neg = np.sqrt(
    ((Y - ideal_neg) ** 2).sum(axis=1)
)

den = d_pos + d_neg

topsis_values = np.divide(
    d_neg,
    den,
    out=np.zeros_like(d_neg),
    where=den != 0
)

topsis = pd.DataFrame({
    "Konsumen": df["Konsumen"],
    "Nilai_TOPSIS": topsis_values
})

topsis = topsis.sort_values(
    "Nilai_TOPSIS",
    ascending=False
).reset_index(drop=True)

topsis["Peringkat_TOPSIS"] = np.arange(
    1, len(topsis) + 1
)


# ==================================================
# 11. PERBANDINGAN SAW DAN TOPSIS
# ==================================================

comparison = saw.merge(
    topsis,
    on="Konsumen"
)

comparison = comparison.sort_values(
    "Peringkat_SAW"
).reset_index(drop=True)


# ==================================================
# 12. MATRIKS NORMALISASI SAW
# ==================================================

norm_saw = pd.DataFrame(
    R,
    columns=KOLOM
)

norm_saw.insert(
    0,
    "Konsumen",
    df["Konsumen"]
)


# ==================================================
# 13. PERBANDINGAN PERINGKAT BOBOT
# ==================================================

perbandingan_bobot = peringkat_awal[
    [
        "Konsumen",
        "Peringkat_Awal",
        "Nilai_SAW_Awal"
    ]
].merge(
    saw[
        [
            "Konsumen",
            "Peringkat_SAW",
            "Nilai_SAW"
        ]
    ],
    on="Konsumen"
)

perbandingan_bobot = perbandingan_bobot.rename(
    columns={
        "Peringkat_SAW": "Peringkat_Setelah_Perubahan",
        "Nilai_SAW": "Nilai_SAW_Setelah_Perubahan"
    }
)

perbandingan_bobot["Perubahan_Peringkat"] = (
    perbandingan_bobot["Peringkat_Awal"]
    - perbandingan_bobot["Peringkat_Setelah_Perubahan"]
)


def status_peringkat(nilai):

    if nilai > 0:
        return "Naik"

    elif nilai < 0:
        return "Turun"

    return "Tetap"


perbandingan_bobot["Status"] = (
    perbandingan_bobot["Perubahan_Peringkat"]
    .apply(status_peringkat)
)

perbandingan_bobot = perbandingan_bobot.sort_values(
    "Peringkat_Setelah_Perubahan"
).reset_index(drop=True)


# ==================================================
# 14. REKOMENDASI PEMASARAN
# ==================================================

median_kunjungan = df["C1_Kunjungan"].median()
median_transaksi = df["C2_Transaksi"].median()
median_frekuensi = df["C3_Frekuensi"].median()
median_recency = df["C4_Recency"].median()
median_rata = df["C5_RataRataTransaksi"].median()


data_rekomendasi = df.merge(
    saw[["Konsumen", "Peringkat_SAW", "Nilai_SAW"]],
    on="Konsumen"
)


def buat_rekomendasi(row):

    if row["C4_Recency"] > median_recency:

        return (
            "Kampanye reaktivasi konsumen melalui "
            "promo khusus, voucher kembali berbelanja, "
            "dan pengingat produk."
        )

    elif (
        row["C3_Frekuensi"] >= median_frekuensi
        and row["C5_RataRataTransaksi"] >= median_rata
    ):

        return (
            "Program loyalitas melalui poin reward, "
            "penawaran eksklusif, dan apresiasi pelanggan."
        )

    elif (
        row["C3_Frekuensi"] >= median_frekuensi
        and row["C5_RataRataTransaksi"] < median_rata
    ):

        return (
            "Strategi bundling produk, cross-selling, "
            "dan penawaran produk tambahan "
            "untuk meningkatkan nilai transaksi."
        )

    elif (
        row["C2_Transaksi"] >= median_transaksi
        or row["C5_RataRataTransaksi"] >= median_rata
    ):

        return (
            "Penawaran produk premium, rekomendasi produk "
            "sesuai riwayat pembelian, dan pengingat transaksi."
        )

    else:

        return (
            "Promosi produk, diskon pembelian, edukasi produk, "
            "dan penawaran untuk mendorong pembelian berulang."
        )


def tentukan_segmen(row):

    if row["C4_Recency"] > median_recency:

        return "Konsumen Tidak Aktif"

    elif (
        row["C3_Frekuensi"] >= median_frekuensi
        and row["C5_RataRataTransaksi"] >= median_rata
    ):

        return "Konsumen Loyal Bernilai Tinggi"

    elif row["C3_Frekuensi"] >= median_frekuensi:

        return "Konsumen Aktif"

    elif (
        row["C2_Transaksi"] >= median_transaksi
        or row["C5_RataRataTransaksi"] >= median_rata
    ):

        return "Konsumen Bernilai Tinggi"

    else:

        return "Konsumen Potensial"


data_rekomendasi["Rekomendasi_Pemasaran"] = (
    data_rekomendasi.apply(
        buat_rekomendasi,
        axis=1
    )
)

data_rekomendasi["Segmen_Konsumen"] = (
    data_rekomendasi.apply(
        tentukan_segmen,
        axis=1
    )
)

data_rekomendasi = data_rekomendasi.sort_values(
    "Peringkat_SAW"
).reset_index(drop=True)


# ==================================================
# 15. RINGKASAN DASHBOARD
# ==================================================

st.subheader("Ringkasan")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Jumlah Konsumen",
    f"{len(df)}"
)

c2.metric(
    "Jumlah Kriteria",
    f"{len(KOLOM)}"
)

c3.metric(
    "Konsumen Terbaik SAW",
    str(saw.iloc[0]["Konsumen"])
)

c4.metric(
    "Konsumen Terbaik TOPSIS",
    str(topsis.iloc[0]["Konsumen"])
)


# ==================================================
# 16. TAB DASHBOARD
# ==================================================

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Data Konsumen",
    "Kriteria & Bobot",
    "Perhitungan SAW",
    "Peringkat & Grafik",
    "Perbandingan TOPSIS",
    "Rekomendasi Pemasaran"
])


# ==================================================
# TAB 1: DATA KONSUMEN
# ==================================================

with tab1:

    st.subheader("Data Keputusan Konsumen")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇️ Unduh Data Konsumen (CSV)",
        df.to_csv(index=False).encode("utf-8"),
        file_name="data_konsumen.csv",
        mime="text/csv"
    )


# ==================================================
# TAB 2: KRITERIA DAN BOBOT
# ==================================================

with tab2:

    st.subheader("Kriteria, Jenis, dan Bobot Efektif")

    bobot_df = pd.DataFrame({
        "Kriteria": [
            NAMA_KRITERIA[c] for c in KOLOM
        ],
        "Jenis": [
            JENIS[c] for c in KOLOM
        ],
        "Bobot Efektif": [
            weights[c] for c in KOLOM
        ]
    })

    st.dataframe(
        bobot_df,
        use_container_width=True,
        hide_index=True
    )

    st.write(
        f"**Total Bobot Efektif: {sum(weights.values()):.4f}**"
    )

    fig, ax = plt.subplots(figsize=(8, 3.8))

    ax.bar(
        bobot_df["Kriteria"],
        bobot_df["Bobot Efektif"]
    )

    ax.set_ylabel("Bobot")
    ax.set_title("Distribusi Bobot Kriteria")
    ax.tick_params(axis="x", rotation=20)
    ax.grid(axis="y", alpha=0.25)

    st.pyplot(fig)
    plt.close(fig)


# ==================================================
# TAB 3: PERHITUNGAN SAW
# ==================================================

with tab3:

    st.subheader("Matriks Keputusan")

    matriks = df[["Konsumen"] + KOLOM].copy()

    st.dataframe(
        matriks,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Matriks Normalisasi SAW")

    st.dataframe(
        norm_saw.round(4),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Benefit: nilai alternatif dibagi nilai maksimum. "
        "Cost: nilai minimum dibagi nilai alternatif."
    )

    st.subheader("Nilai Preferensi SAW")

    st.dataframe(
        saw,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇️ Unduh Matriks Normalisasi SAW (CSV)",
        norm_saw.to_csv(index=False).encode("utf-8"),
        file_name="normalisasi_saw.csv",
        mime="text/csv"
    )


# ==================================================
# TAB 4: PERINGKAT DAN GRAFIK
# ==================================================

with tab4:

    st.subheader("Peringkat Konsumen Berdasarkan SAW")

    st.dataframe(
        saw,
        use_container_width=True,
        hide_index=True
    )

    fig, ax = plt.subplots(figsize=(10, 4.5))

    chart = saw.sort_values(
        "Nilai_SAW",
        ascending=True
    )

    ax.barh(
        chart["Konsumen"],
        chart["Nilai_SAW"]
    )

    ax.set_xlabel("Nilai Preferensi SAW")
    ax.set_ylabel("Konsumen")
    ax.set_title("Peringkat Konsumen Potensial - SAW")
    ax.grid(axis="x", alpha=0.25)

    st.pyplot(fig)
    plt.close(fig)

    st.download_button(
        "⬇️ Unduh Hasil Peringkat SAW (CSV)",
        saw.to_csv(index=False).encode("utf-8"),
        file_name="hasil_peringkat_saw.csv",
        mime="text/csv"
    )

    # Perbandingan peringkat bobot

    st.divider()

    st.subheader(
        "Perbandingan Peringkat Sebelum dan Sesudah Perubahan Bobot"
    )

    st.caption(
        "Peringkat awal menggunakan bobot default, "
        "sedangkan peringkat terbaru menggunakan bobot "
        "yang telah diubah melalui sidebar."
    )

    st.dataframe(
        perbandingan_bobot.round(4),
        use_container_width=True,
        hide_index=True
    )

    jumlah_naik = (
        perbandingan_bobot["Status"] == "Naik"
    ).sum()

    jumlah_turun = (
        perbandingan_bobot["Status"] == "Turun"
    ).sum()

    jumlah_tetap = (
        perbandingan_bobot["Status"] == "Tetap"
    ).sum()

    col1, col2, col3 = st.columns(3)

    col1.metric("Peringkat Naik", jumlah_naik)
    col2.metric("Peringkat Turun", jumlah_turun)
    col3.metric("Peringkat Tetap", jumlah_tetap)

    st.download_button(
        "⬇️ Unduh Perbandingan Peringkat (CSV)",
        perbandingan_bobot.to_csv(index=False).encode("utf-8"),
        file_name="perbandingan_peringkat_bobot.csv",
        mime="text/csv"
    )


# ==================================================
# TAB 5: PERBANDINGAN SAW DAN TOPSIS
# ==================================================

with tab5:

    st.subheader("Perbandingan Hasil SAW dan TOPSIS")

    st.dataframe(
        comparison.round(5),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Nilai SAW dan TOPSIS memiliki skala perhitungan "
        "berbeda. Bandingkan terutama urutan peringkatnya."
    )

    fig, ax = plt.subplots(figsize=(10, 4.5))

    plot_df = comparison.sort_values(
        "Peringkat_SAW"
    )

    x = np.arange(len(plot_df))
    width = 0.38

    ax.bar(
        x - width / 2,
        plot_df["Peringkat_SAW"],
        width,
        label="Peringkat SAW"
    )

    ax.bar(
        x + width / 2,
        plot_df["Peringkat_TOPSIS"],
        width,
        label="Peringkat TOPSIS"
    )

    ax.set_xticks(x)

    ax.set_xticklabels(
        plot_df["Konsumen"],
        rotation=45
    )

    ax.set_ylabel("Peringkat (1 = terbaik)")
    ax.set_title("Perbandingan Peringkat SAW dan TOPSIS")

    ax.invert_yaxis()
    ax.legend()
    ax.grid(axis="y", alpha=0.2)

    st.pyplot(fig)
    plt.close(fig)

    st.download_button(
        "⬇️ Unduh Perbandingan SAW-TOPSIS (CSV)",
        comparison.to_csv(index=False).encode("utf-8"),
        file_name="perbandingan_saw_topsis.csv",
        mime="text/csv"
    )


# ==================================================
# TAB 6: REKOMENDASI PEMASARAN
# ==================================================

with tab6:

    st.subheader("Rekomendasi Strategi Pemasaran")

    st.write(
        "Rekomendasi pemasaran diberikan berdasarkan "
        "karakteristik aktivitas konsumen, nilai transaksi, "
        "frekuensi pembelian, recency, dan peringkat SAW."
    )

    st.caption(
        "Pengelompokan konsumen menggunakan nilai median "
        "dari masing-masing kriteria."
    )

    st.divider()

    st.subheader("Hasil Rekomendasi per Konsumen")

    tabel_rekomendasi = data_rekomendasi[
        [
            "Konsumen",
            "Peringkat_SAW",
            "Segmen_Konsumen",
            "Rekomendasi_Pemasaran"
        ]
    ]

    st.dataframe(
        tabel_rekomendasi,
        use_container_width=True,
        hide_index=True
    )

    # Distribusi segmen

    st.divider()

    st.subheader("Distribusi Segmen Konsumen")

    distribusi_segmen = (
        data_rekomendasi["Segmen_Konsumen"]
        .value_counts()
    )

    col1, col2 = st.columns(2)

    with col1:

        tabel_segmen = (
            distribusi_segmen
            .rename_axis("Segmen Konsumen")
            .reset_index(name="Jumlah Konsumen")
        )

        st.dataframe(
            tabel_segmen,
            use_container_width=True,
            hide_index=True
        )

    with col2:

        fig, ax = plt.subplots(figsize=(7, 4))

        distribusi_segmen.plot(
            kind="bar",
            ax=ax
        )

        ax.set_title("Distribusi Segmen Konsumen")
        ax.set_xlabel("Segmen Konsumen")
        ax.set_ylabel("Jumlah Konsumen")
        ax.tick_params(axis="x", rotation=35)
        ax.grid(axis="y", alpha=0.2)

        st.pyplot(fig)
        plt.close(fig)

    # Rekomendasi untuk konsumen terbaik

    st.divider()

    st.subheader("Rekomendasi untuk Konsumen Prioritas")

    konsumen_prioritas = data_rekomendasi.iloc[0]

    st.success(
        f"Konsumen prioritas berdasarkan SAW: "
        f"{konsumen_prioritas['Konsumen']}"
    )

    st.write(
        f"**Segmen:** {konsumen_prioritas['Segmen_Konsumen']}"
    )

    st.write(
        f"**Strategi pemasaran:** "
        f"{konsumen_prioritas['Rekomendasi_Pemasaran']}"
    )

    # Download rekomendasi

    st.download_button(
        "⬇️ Unduh Rekomendasi Pemasaran (CSV)",
        data_rekomendasi.to_csv(index=False).encode("utf-8"),
        file_name="rekomendasi_pemasaran.csv",
        mime="text/csv"
    )


# ==================================================
# 17. INTERPRETASI OTOMATIS
# ==================================================

st.divider()

st.subheader("Interpretasi Otomatis")

best_saw = saw.iloc[0]
best_topsis = topsis.iloc[0]

st.write(
    f"Berdasarkan bobot dan data yang sedang digunakan, "
    f"metode SAW menempatkan **{best_saw['Konsumen']}** "
    f"pada peringkat pertama dengan nilai "
    f"**{best_saw['Nilai_SAW']:.4f}**."
)

st.write(
    f"Metode TOPSIS menempatkan "
    f"**{best_topsis['Konsumen']}** pada peringkat pertama "
    f"dengan nilai preferensi "
    f"**{best_topsis['Nilai_TOPSIS']:.4f}**. "
    "Perbedaan peringkat dapat terjadi karena SAW "
    "menjumlahkan nilai normalisasi terbobot, "
    "sedangkan TOPSIS mempertimbangkan jarak terhadap "
    "solusi ideal positif dan negatif."
)

st.info(
    "Catatan akademik: C5 dihitung sebagai C2_Transaksi "
    "dibagi C3_Frekuensi. Karena C5 berkaitan dengan C2 "
    "dan C3, jelaskan alasan pemilihan kriteria ini "
    "dalam laporan."
)

st.caption(
    "Dashboard praktikum Analisis Perilaku Konsumen | "
    "Metode SAW dan TOPSIS"
)
