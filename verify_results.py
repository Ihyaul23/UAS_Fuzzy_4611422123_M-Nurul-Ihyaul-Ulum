import pandas as pd
import numpy as np

# Data PERSIS sesuai Excel
data = {
    'C1_Harga': [2, 3, 2, 3, 1],      # Cost
    'C2_Kecepatan': [3, 3, 4, 4, 1],  # Benefit
    'C3_Latency': [2, 2, 1, 2, 3],    # Cost
    'C4_FUP': [4, 4, 3, 2, 1],        # Benefit
    'C5_Rating': [3, 3, 4, 1, 2]      # Benefit
}
alternatives = ['IndiHome', 'Biznet', 'MyRepublic', 'First Media', 'Oxygen']
weights = [0.25, 0.30, 0.20, 0.15, 0.10]
criteria_types = ['cost', 'benefit', 'cost', 'benefit', 'benefit']

df = pd.DataFrame(data, index=alternatives)

print("=== VERIFIKASI DATA SESUAI EXCEL ===")
print("Data Alternatif:")
print(df)
print(f"\nBobot: {weights}")
print(f"Tipe Kriteria: {criteria_types}")

# SAW Calculation
print("\n=== METODE SAW ===")
normalized = df.copy().astype(float)

print("Proses Normalisasi:")
for i, col in enumerate(df.columns):
    if criteria_types[i] == 'benefit':
        max_val = df[col].max()
        normalized[col] = df[col] / max_val
        print(f"{col} (Benefit): dibagi {max_val} = {(df[col] / max_val).tolist()}")
    else:  # cost
        min_val = df[col].min()
        normalized[col] = min_val / df[col]
        print(f"{col} (Cost): {min_val} dibagi nilai = {(min_val / df[col]).tolist()}")

print(f"\nMatriks Ternormalisasi:")
print(normalized.round(4))

# Perhitungan skor SAW
scores_saw = (normalized * weights).sum(axis=1)
print(f"\nSkor SAW:")
for alt, score in scores_saw.items():
    print(f"{alt}: {score:.4f}")

ranking_saw = scores_saw.rank(ascending=False)
print(f"\nRanking SAW:")
for alt, rank in ranking_saw.items():
    print(f"{alt}: Rank {int(rank)}")

# WP Calculation
print("\n=== METODE WP ===")
total_weight = sum(weights)
w_normalized = [w / total_weight for w in weights]
print(f"Bobot Ternormalisasi: {[round(w, 4) for w in w_normalized]}")

result_wp = np.ones(len(df))

print("Proses Perhitungan WP:")
for i, col in enumerate(df.columns):
    if criteria_types[i] == 'benefit':
        temp = np.power(df[col].astype(float), w_normalized[i])
        result_wp *= temp
        print(f"{col} (Benefit): {df[col].tolist()} ^ {w_normalized[i]:.4f} = {temp.round(4).tolist()}")
    else:  # cost
        temp = np.power(1.0 / df[col].astype(float), w_normalized[i])
        result_wp *= temp
        print(f"{col} (Cost): (1/{df[col].tolist()}) ^ {w_normalized[i]:.4f} = {temp.round(4).tolist()}")

print(f"\nSkor WP:")
for i, alt in enumerate(alternatives):
    print(f"{alt}: {result_wp[i]:.4f}")

ranking_wp = pd.Series(result_wp, index=alternatives).rank(ascending=False)
print(f"\nRanking WP:")
for alt, rank in ranking_wp.items():
    print(f"{alt}: Rank {int(rank)}")

print("\n=== HASIL AKHIR ===")
final_results = pd.DataFrame({
    'Alternatif': alternatives,
    'Skor SAW': [f"{score:.4f}" for score in scores_saw],
    'Ranking SAW': [int(rank) for rank in ranking_saw],
    'Skor WP': [f"{score:.4f}" for score in result_wp],
    'Ranking WP': [int(rank) for rank in ranking_wp]
})
print(final_results)

print(f"\nAlternatif Terbaik:")
print(f"SAW: {scores_saw.idxmax()}")
print(f"WP: {pd.Series(result_wp, index=alternatives).idxmax()}")