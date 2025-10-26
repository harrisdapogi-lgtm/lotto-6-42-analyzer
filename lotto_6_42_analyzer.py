import pandas as pd
import random
import os
from collections import Counter
from datetime import datetime
import matplotlib.pyplot as plt

# === SETTINGS ===
manual_csv = "lotto_6_42_history_manual.csv"   # latest draws you copy manually
history_csv = "lotto_6_42_history.csv"        # master history (auto-updated)
log_csv = "lotto_6_42_predictions_log.csv"    # prediction log
num_to_pick = 6
suggestions = 5

# === STEP A: LOAD MANUAL CSV ===
if not os.path.exists(manual_csv):
    raise SystemExit(f"ERROR: Could not find {manual_csv}. Put your saved CSV in the same folder and run again.")

df_manual = pd.read_csv(manual_csv)
df_manual.columns = [c.strip() for c in df_manual.columns]

required = ["DrawDate", "Num1", "Num2", "Num3", "Num4", "Num5", "Num6"]
missing = [c for c in required if c not in df_manual.columns]
if missing:
    raise SystemExit(f"ERROR: Your CSV is missing required columns: {missing}.")

# clean up
df_manual = df_manual[required].dropna()
for col in required[1:]:
    df_manual[col] = pd.to_numeric(df_manual[col], errors="coerce")
df_manual = df_manual.dropna()
df_manual[required[1:]] = df_manual[required[1:]].astype(int)

# === STEP B: AUTO-MERGE INTO MASTER HISTORY ===
if os.path.exists(history_csv):
    df_history = pd.read_csv(history_csv)
    df_all = pd.concat([df_history, df_manual], ignore_index=True).drop_duplicates(subset=["DrawDate"]).sort_values("DrawDate")
else:
    df_all = df_manual.sort_values("DrawDate")

df_all.to_csv(history_csv, index=False)
print(f"✅ History updated: {len(df_all)} total draws saved to {history_csv}")

# === STEP C: FREQUENCY ANALYSIS ===
all_numbers = df_all[['Num1','Num2','Num3','Num4','Num5','Num6']].values.flatten()
freq = Counter(all_numbers)

# Normalize weights for prediction
total_occurrences = sum(freq.values())
weights = {n: (freq.get(n, 0) + 0.1) / (total_occurrences + 0.1*42) for n in range(1, 43)}

# === STEP D: DISPLAY HOT & COLD NUMBERS CHART ===
plt.figure(figsize=(10,5))
sorted_freq = sorted(freq.items(), key=lambda x: x[0])
nums, counts = zip(*sorted_freq)
plt.bar(nums, counts)
plt.title("PCSO Lotto 6/42 — Number Frequency (Hot & Cold)")
plt.xlabel("Number")
plt.ylabel("Times Drawn")
plt.xticks(range(1,43))
plt.grid(axis="y", linestyle="--", alpha=0.6)
plt.tight_layout()
plt.show()

# Print summary
hot = [n for n, c in Counter(freq).most_common(10)]
cold = [n for n, c in Counter(freq).most_common()[-10:]]
print(f"\n🔥 Hot Numbers (Top 10): {hot}")
print(f"🧊 Cold Numbers (Least Drawn 10): {cold}")

# === STEP E: SMART COMBINATION GENERATOR ===
past_combos = {tuple(sorted(row[1:])) for row in df_all.itertuples(index=False, name=None)}

def is_too_consecutive(combo):
    """Reject combos with 3 or more consecutive numbers."""
    sorted_combo = sorted(combo)
    streak = 1
    for i in range(1, len(sorted_combo)):
        if sorted_combo[i] == sorted_combo[i-1] + 1:
            streak += 1
            if streak >= 3:
                return True
        else:
            streak = 1
    return False

def weighted_combination():
    while True:
        pool = random.choices(population=list(weights.keys()), weights=list(weights.values()), k=300)
        combo = sorted(random.sample(sorted(set(pool)), num_to_pick))
        if tuple(combo) not in past_combos and not is_too_consecutive(combo):
            return combo  # new and valid combination

combos = [weighted_combination() for _ in range(suggestions)]

print("\n🎯 Smart Weighted Lotto 6/42 Suggestions (Avoids repeats & 3+ consecutive):")
for i, c in enumerate(combos, 1):
    print(f"{i}: {c}")

# === STEP F: LOG PREDICTIONS ===
now = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
df_log_new = pd.DataFrame({
    "Timestamp": [now]*len(combos),
    "Combination": [", ".join(map(str, c)) for c in combos]
})

if os.path.exists(log_csv):
    df_old_log = pd.read_csv(log_csv)
    df_log = pd.concat([df_old_log, df_log_new], ignore_index=True)
else:
    df_log = df_log_new

df_log.to_csv(log_csv, index=False)
print(f"📝 Logged {len(combos)} predictions to {log_csv}")
