import streamlit as st
import pandas as pd
import numpy as np

def fuzzy_saw(data, weights, criteria_types):
    """
    Fuzzy SAW (Simple Additive Weighting) - Sesuai dengan Excel
    """
    normalized = data.copy().astype(float)
    
    for i, col in enumerate(data.columns):
        if criteria_types[i] == 'benefit':
            # Benefit: Xij / Max(Xij)
            normalized[col] = data[col] / data[col].max()
        else:  # cost
            # Cost: Min(Xij) / Xij
            normalized[col] = data[col].min() / data[col]
    
    # Perhitungan skor SAW: Σ(Wj * Rij)
    scores = (normalized * weights).sum(axis=1)
    return normalized, scores

def weighted_product(data, weights, criteria_types):
    """
    Weighted Product (WP) - Sesuai dengan Excel
    """
    # Normalisasi bobot: Wj / Σ(Wj)
    total_weight = sum(weights)
    w_normalized = [w / total_weight for w in weights]
    
    # Perhitungan WP
    result = np.ones(len(data))
    
    for i, col in enumerate(data.columns):
        if criteria_types[i] == 'benefit':
            # Benefit: (Xij)^Wj
            result *= np.power(data[col].astype(float), w_normalized[i])
        else:  # cost
            # Cost: (1/Xij)^Wj
            result *= np.power(1.0 / data[col].astype(float), w_normalized[i])
    
    return result, w_normalized

# Konfigurasi halaman
st.set_page_config(
    page_title="Fuzzy SAW & WP Analysis",
    page_icon="📊",
    layout="wide"
)

# Header
st.title("📊 Analisis Perbandingan Metode Fuzzy SAW dan WP")
st.markdown("### Pemilihan Paket Layanan Internet Rumah (ISP)")

# Sidebar
st.sidebar.header("⚙️ Pengaturan")

# Pilihan mode input
input_mode = st.sidebar.radio(
    "Pilih Mode Input:",
    ["🏠 Data Default ISP (Sesuai Excel)", "✏️ Input Manual"]
)

if input_mode == "🏠 Data Default ISP (Sesuai Excel)":
    # Data default ISP SESUAI EXCEL
    st.subheader("🌐 Data Penyedia Layanan Internet (ISP)")
    
    # Data yang benar sesuai Excel
    default_data = {
        'C1_Harga': [2, 3, 2, 3, 1],      # Cost
        'C2_Kecepatan': [3, 3, 4, 4, 1],  # Benefit
        'C3_Latency': [2, 2, 1, 2, 3],    # Cost
        'C4_FUP': [4, 4, 3, 2, 1],        # Benefit
        'C5_Rating': [3, 3, 4, 1, 2]      # Benefit
    }
    default_alternatives = ['IndiHome', 'Biznet', 'MyRepublic', 'First Media', 'Oxygen']
    default_weights = [0.25, 0.30, 0.20, 0.15, 0.10]  # Sesuai Excel
    default_types = ['cost', 'benefit', 'cost', 'benefit', 'benefit']  # Sesuai Excel
    
    df = pd.DataFrame(default_data, index=default_alternatives)
    weights = default_weights.copy()
    criteria_types = default_types.copy()
    
    # Tampilkan data dalam format yang lebih menarik
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("**📋 Data Alternatif (Nilai Crisp 1-4):**")
        st.dataframe(df, use_container_width=True)
    
    with col2:
        st.markdown("**📊 Informasi Kriteria:**")
        criteria_info = pd.DataFrame({
            'Kriteria': ['C1_Harga', 'C2_Kecepatan', 'C3_Latency', 'C4_FUP', 'C5_Rating'],
            'Nama': ['Harga/Bulan', 'Kecepatan Internet', 'Latency (ms)', 'FUP/Kuota', 'Rating Pelanggan'],
            'Tipe': ['Cost ⬇️', 'Benefit ⬆️', 'Cost ⬇️', 'Benefit ⬆️', 'Benefit ⬆️'],
            'Bobot': [f"{w:.2f}" for w in default_weights]
        })
        st.dataframe(criteria_info, use_container_width=True)
    
    # Option untuk mengubah bobot
    if st.sidebar.checkbox("🔧 Ubah Bobot Kriteria"):
        st.sidebar.markdown("**Atur Bobot (Total = 1.0):**")
        for i, criterion in enumerate(['C1_Harga', 'C2_Kecepatan', 'C3_Latency', 'C4_FUP', 'C5_Rating']):
            weights[i] = st.sidebar.slider(
                f"{criterion}:", 
                min_value=0.0, 
                max_value=1.0, 
                value=weights[i], 
                step=0.05
            )
        
        total_weight = sum(weights)
        st.sidebar.metric("Total Bobot", f"{total_weight:.2f}")
        
        if abs(total_weight - 1.0) > 0.01:
            st.sidebar.warning("⚠️ Total bobot sebaiknya = 1.0")

else:
    # Input manual
    st.subheader("✏️ Input Data Manual")
    
    # Pengaturan jumlah alternatif dan kriteria
    col1, col2 = st.sidebar.columns(2)
    with col1:
        num_alternatives = st.number_input("Jumlah Alternatif:", min_value=2, max_value=10, value=3)
    with col2:
        num_criteria = st.number_input("Jumlah Kriteria:", min_value=2, max_value=10, value=3)
    
    # Input nama alternatif
    st.sidebar.markdown("**📝 Nama Alternatif:**")
    alternatives = []
    for i in range(num_alternatives):
        alt_name = st.sidebar.text_input(f"Alternatif {i+1}:", value=f"A{i+1}", key=f"alt_{i}")
        alternatives.append(alt_name)
    
    # Input nama kriteria dan tipe
    st.sidebar.markdown("**📊 Kriteria:**")
    criteria = []
    criteria_types = []
    weights = []
    
    for i in range(num_criteria):
        st.sidebar.markdown(f"**Kriteria {i+1}:**")
        col1, col2 = st.sidebar.columns(2)
        with col1:
            crit_name = st.text_input("Nama:", value=f"C{i+1}", key=f"crit_{i}")
            criteria.append(crit_name)
        with col2:
            ctype = st.selectbox("Tipe:", ["benefit", "cost"], key=f"type_{i}")
            criteria_types.append(ctype)
        
        weight = st.sidebar.number_input("Bobot:", min_value=0.0, max_value=1.0, value=round(1.0/num_criteria, 2), step=0.05, key=f"weight_{i}")
        weights.append(weight)
    
    # Cek total bobot
    total_weight = sum(weights)
    st.sidebar.metric("Total Bobot", f"{total_weight:.2f}")
    if abs(total_weight - 1.0) > 0.01:
        st.sidebar.warning("⚠️ Total bobot sebaiknya = 1.0")
    
    # Input data nilai
    st.markdown("**📊 Input Nilai Alternatif:**")
    data_input = {}
    
    # Buat form input dalam bentuk tabel
    for criterion in criteria:
        data_input[criterion] = []
    
    # Header tabel
    cols = st.columns(len(criteria) + 1)
    cols[0].markdown("**Alternatif**")
    for i, criterion in enumerate(criteria):
        cols[i+1].markdown(f"**{criterion}**")
    
    # Input data untuk setiap alternatif
    for alt_idx, alt in enumerate(alternatives):
        cols = st.columns(len(criteria) + 1)
        cols[0].markdown(f"**{alt}**")
        for crit_idx, criterion in enumerate(criteria):
            value = cols[crit_idx+1].number_input(
                f"", 
                min_value=0.1, 
                value=1.0, 
                step=0.1,
                key=f"val_{alt_idx}_{crit_idx}"
            )
            data_input[criterion].append(value)
    
    df = pd.DataFrame(data_input, index=alternatives)

# Tampilkan data final dan perhitungan
if 'df' in locals() and len(df) > 0:
    st.markdown("---")
    
    # Pilih metode
    st.subheader("🔬 Pilih Metode Analisis")
    method = st.selectbox(
        "Metode Perhitungan:", 
        ["🔢 Fuzzy SAW", "⚖️ Weighted Product", "📊 Perbandingan Keduanya"],
        index=2
    )
    
    # Tombol hitung dengan styling
    if st.button("🚀 Mulai Perhitungan", type="primary", use_container_width=True):
        
        # Validasi data
        if sum(weights) == 0:
            st.error("❌ Total bobot tidak boleh 0!")
            st.stop()
        
        if df.isnull().any().any():
            st.error("❌ Ada data yang kosong!")
            st.stop()
        
        if (df <= 0).any().any():
            st.error("❌ Semua nilai harus lebih besar dari 0!")
            st.stop()
        
        try:
            if method in ["🔢 Fuzzy SAW", "📊 Perbandingan Keduanya"]:
                st.markdown("---")
                st.subheader("🔢 Hasil Metode SAW (Simple Additive Weighting)")
                
                normalized_saw, scores_saw = fuzzy_saw(df, weights, criteria_types)
                
                # Tampilkan proses perhitungan
                with st.expander("📖 Lihat Proses Perhitungan SAW", expanded=False):
                    st.markdown("**1️⃣ Rumus Normalisasi:**")
                    st.write("- Benefit: Rij = Xij / Max(Xij)")
                    st.write("- Cost: Rij = Min(Xij) / Xij")
                    
                    st.markdown("**2️⃣ Matriks Ternormalisasi (Rij):**")
                    st.dataframe(normalized_saw.round(4), use_container_width=True)
                    
                    st.markdown("**3️⃣ Rumus Skor SAW:**")
                    st.write("Skor = Σ(Wj × Rij)")
                    
                    # Tampilkan bobot
                    weight_df = pd.DataFrame({
                        'Kriteria': df.columns,
                        'Bobot (Wj)': [f"{w:.3f}" for w in weights],
                        'Tipe': [f"{'📈 Benefit' if t == 'benefit' else '📉 Cost'}" for t in criteria_types]
                    })
                    st.dataframe(weight_df, use_container_width=True)
                
                # Hasil akhir SAW
                result_saw = pd.DataFrame({
                    'Alternatif': df.index,
                    'Skor SAW': scores_saw.round(4),
                    'Ranking': scores_saw.rank(ascending=False).astype(int)
                }).sort_values('Skor SAW', ascending=False)
                
                st.markdown("**🏆 Hasil Akhir SAW:**")
                
                # Highlight alternatif terbaik
                def highlight_best(row):
                    if row['Ranking'] == 1:
                        return ['background-color: #90EE90'] * len(row)
                    return [''] * len(row)
                
                st.dataframe(
                    result_saw.style.apply(highlight_best, axis=1),
                    use_container_width=True
                )
            
            if method in ["⚖️ Weighted Product", "📊 Perbandingan Keduanya"]:
                st.markdown("---")
                st.subheader("⚖️ Hasil Metode WP (Weighted Product)")
                
                scores_wp, w_norm = weighted_product(df, weights, criteria_types)
                
                # Tampilkan proses perhitungan
                with st.expander("📖 Lihat Proses Perhitungan WP", expanded=False):
                    st.markdown("**1️⃣ Normalisasi Bobot:**")
                    st.write("Wj = Bobot_j / Σ(Bobot)")
                    
                    weight_norm_df = pd.DataFrame({
                        'Kriteria': df.columns,
                        'Bobot Asli': [f"{w:.3f}" for w in weights],
                        'Bobot Ternormalisasi (Wj)': [f"{w:.4f}" for w in w_norm],
                        'Tipe': [f"{'📈 Benefit' if t == 'benefit' else '📉 Cost'}" for t in criteria_types]
                    })
                    st.dataframe(weight_norm_df, use_container_width=True)
                    
                    st.markdown("**2️⃣ Rumus Skor WP:**")
                    st.write("- Benefit: (Xij)^Wj")
                    st.write("- Cost: (1/Xij)^Wj")
                    st.write("Skor = Π(Sij^Wj)")
                
                # Hasil akhir WP
                result_wp = pd.DataFrame({
                    'Alternatif': df.index,
                    'Skor WP': scores_wp.round(4),
                    'Ranking': pd.Series(scores_wp).rank(ascending=False).astype(int)
                }).sort_values('Skor WP', ascending=False)
                
                st.markdown("**🏆 Hasil Akhir WP:**")
                st.dataframe(
                    result_wp.style.apply(highlight_best, axis=1),
                    use_container_width=True
                )
            
            # Perbandingan jika keduanya
            if method == "📊 Perbandingan Keduanya":
                st.markdown("---")
                st.subheader("📊 Analisis Perbandingan SAW vs WP")
                
                comparison = pd.DataFrame({
                    'Alternatif': df.index,
                    'Skor SAW': scores_saw.round(4),
                    'Ranking SAW': scores_saw.rank(ascending=False).astype(int),
                    'Skor WP': scores_wp.round(4),
                    'Ranking WP': pd.Series(scores_wp).rank(ascending=False).astype(int)
                })
                
                # Tambahkan kolom selisih ranking
                comparison['Selisih Ranking'] = comparison['Ranking WP'] - comparison['Ranking SAW']
                
                st.dataframe(comparison, use_container_width=True)
                
                # Analisis perbandingan
                col1, col2, col3 = st.columns(3)
                
                # Alternatif terbaik - perbaikan error handling
                try:
                    best_saw_mask = comparison['Ranking SAW'] == 1
                    best_wp_mask = comparison['Ranking WP'] == 1
                    
                    if best_saw_mask.any():
                        best_saw = comparison.loc[best_saw_mask, 'Alternatif'].iloc[0]
                    else:
                        best_saw = "Tidak ditemukan"
                    
                    if best_wp_mask.any():
                        best_wp = comparison.loc[best_wp_mask, 'Alternatif'].iloc[0]
                    else:
                        best_wp = "Tidak ditemukan"
                    
                    with col1:
                        st.metric("🥇 Terbaik SAW", best_saw)
                    with col2:
                        st.metric("🥇 Terbaik WP", best_wp)
                    with col3:
                        # Korelasi ranking
                        correlation = comparison['Ranking SAW'].corr(comparison['Ranking WP'])
                        st.metric("📈 Korelasi Ranking", f"{correlation:.3f}")
                    
                    # Status perbandingan
                    if best_saw == best_wp and best_saw != "Tidak ditemukan":
                        st.success(f"✅ **Konsisten!** Kedua metode memilih **{best_saw}** sebagai alternatif terbaik")
                    else:
                        st.warning(f"⚠️ **Hasil Berbeda:** SAW memilih **{best_saw}**, WP memilih **{best_wp}**")
                    
                    # Interpretasi korelasi
                    if correlation > 0.8:
                        st.info("🔵 **Korelasi Tinggi** - Kedua metode memberikan hasil yang sangat konsisten")
                    elif correlation > 0.5:
                        st.warning("🟡 **Korelasi Sedang** - Ada beberapa perbedaan dalam ranking")
                    else:
                        st.error("🔴 **Korelasi Rendah** - Hasil kedua metode sangat berbeda")
                        
                except Exception as e:
                    st.error(f"Error dalam analisis perbandingan: {str(e)}")
        
        except Exception as e:
            st.error(f"❌ Terjadi kesalahan dalam perhitungan: {str(e)}")
            st.write("Pastikan semua data sudah diisi dengan benar dan tidak ada nilai 0 atau negatif.")

# Footer informasi
st.sidebar.markdown("---")
st.sidebar.markdown("### 📚 Informasi Metode")
st.sidebar.markdown("""
**SAW (Simple Additive Weighting):**
- Metode penjumlahan terbobot
- Cocok untuk kriteria yang dapat dikompensasi
- Hasil dalam rentang [0,1]

**WP (Weighted Product):**
- Metode perkalian terbobot
- Tidak ada kompensasi antar kriteria
- Hasil berupa nilai absolut
""")

st.sidebar.markdown("### 🎯 Tipe Kriteria")
st.sidebar.markdown("""
- **Benefit (⬆️):** Semakin besar semakin baik
- **Cost (⬇️):** Semakin kecil semakin baik
""")

st.sidebar.markdown("### 📊 Bobot Kriteria (Excel)")
st.sidebar.markdown("""
- **C1 (Harga):** 25% - Cost
- **C2 (Kecepatan):** 30% - Benefit  
- **C3 (Latency):** 20% - Cost
- **C4 (FUP):** 15% - Benefit
- **C5 (Rating):** 10% - Benefit
""")