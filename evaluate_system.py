# ============================================================
# evaluate_system.py
# Phase A11 - System Evaluation & Graph Generation
# ============================================================
# PURPOSE:
#   Reads interaction_logs.csv and generates all evaluation
#   graphs and metrics needed for the dissertation results chapter.
#
# GRAPHS GENERATED:
#   1. Safety Decision Distribution (pie chart)
#   2. ASR Confidence Distribution (histogram)
#   3. Intent Classification Distribution (bar chart)
#   4. Intent Confidence Distribution (histogram)
#   5. Execution Success Rate (bar chart)
#   6. Clarification & Rejection Rate by Intent (stacked bar)
#   7. Interaction Type Breakdown (pie chart)
#   8. BERT Accuracy on Test Set (bar chart)
#
# HOW TO RUN:
#   python evaluate_system.py
#
# OUTPUT:
#   evaluation_results/ folder with all graphs as PNG files
#   + printed summary table of all metrics
# ============================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import os
import ast
from sklearn.metrics import classification_report, confusion_matrix
import seaborn as sns

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------
LOG_FILE    = "interaction_logs.csv"
OUTPUT_DIR  = "evaluation_results"
DATASET     = r"C:\Cmet Semester 2\Robot_NLP_Project\data\dataset_v2.csv"

# Colour palette
COLORS = {
    "EXECUTE" : "#2ecc71",
    "CONFIRM" : "#3498db",
    "CLARIFY" : "#f39c12",
    "REPEAT"  : "#e74c3c",
    "ASR_REJECT": "#9b59b6",
    "primary" : "#2c3e50",
    "secondary": "#7f8c8d",
    "accent"  : "#3498db"
}

# --------------------------------------------------
# SETUP OUTPUT DIRECTORY
# --------------------------------------------------
os.makedirs(OUTPUT_DIR, exist_ok=True)
print("=" * 60)
print("Phase A11 - System Evaluation")
print("=" * 60)

# --------------------------------------------------
# LOAD LOG DATA
# --------------------------------------------------
print(f"\nLoading log data from: {LOG_FILE}")

try:
    df = pd.read_csv(LOG_FILE)
    print(f"Total interactions logged: {len(df)}")
except FileNotFoundError:
    print(f"ERROR: {LOG_FILE} not found.")
    print("Run stress_test.py first to generate log data.")
    raise SystemExit(1)

# Clean data
df["asr_confidence"]    = pd.to_numeric(df["asr_confidence"],    errors="coerce")
df["intent_confidence"] = pd.to_numeric(df["intent_confidence"], errors="coerce")
df["final_confidence"]  = pd.to_numeric(df["final_confidence"],  errors="coerce")
df["executed"]          = pd.to_numeric(df["executed"],          errors="coerce")

print(f"Valid ASR records   : {df['asr_confidence'].notna().sum()}")
print(f"Valid intent records: {df['intent_confidence'].notna().sum()}")
print(f"Executed commands   : {int(df['executed'].sum())}")
print("")

# --------------------------------------------------
# HELPER: Save figure
# --------------------------------------------------
def save_fig(name, title):
    path = os.path.join(OUTPUT_DIR, name)
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {name}")

# ==============================================================
# GRAPH 1 — Safety Decision Distribution (Pie Chart)
# ==============================================================
print("Generating Graph 1: Safety Decision Distribution...")

safety_counts = df["safety_decision"].value_counts()

fig, ax = plt.subplots(figsize=(8, 6))

color_list = [COLORS.get(k, "#95a5a6") for k in safety_counts.index]

wedges, texts, autotexts = ax.pie(
    safety_counts.values,
    labels=safety_counts.index,
    autopct="%1.1f%%",
    colors=color_list,
    startangle=140,
    textprops={"fontsize": 12}
)

for at in autotexts:
    at.set_fontsize(11)
    at.set_fontweight("bold")

ax.set_title("Safety Decision Distribution\n(All Interactions)", fontsize=14, fontweight="bold", pad=20)

legend_labels = [f"{k}: {v} ({v/len(df)*100:.1f}%)" for k, v in safety_counts.items()]
ax.legend(wedges, legend_labels, loc="lower center", bbox_to_anchor=(0.5, -0.15), fontsize=10)

save_fig("graph1_safety_distribution.png", "Safety Decision Distribution")

# ==============================================================
# GRAPH 2 — ASR Confidence Distribution (Histogram)
# ==============================================================
print("Generating Graph 2: ASR Confidence Distribution...")

asr_data = df["asr_confidence"].dropna()

fig, ax = plt.subplots(figsize=(9, 5))

n, bins, patches = ax.hist(asr_data, bins=20, color=COLORS["accent"],
                            edgecolor="white", alpha=0.85)

# Colour bars below threshold red
for patch, left in zip(patches, bins[:-1]):
    if left < 0.30:
        patch.set_facecolor(COLORS["REPEAT"])

ax.axvline(x=0.30, color=COLORS["REPEAT"],  linestyle="--", linewidth=2, label="ASR Reject Threshold (0.30)")
ax.axvline(x=0.50, color=COLORS["CLARIFY"], linestyle="--", linewidth=2, label="Safety Min Threshold (0.50)")

ax.set_xlabel("ASR Confidence Score", fontsize=12)
ax.set_ylabel("Number of Interactions", fontsize=12)
ax.set_title("ASR Confidence Distribution", fontsize=14, fontweight="bold")
ax.legend(fontsize=10)
ax.grid(axis="y", alpha=0.3)

ax.text(0.02, 0.95, f"Mean: {asr_data.mean():.3f}\nStd: {asr_data.std():.3f}\nMin: {asr_data.min():.3f}\nMax: {asr_data.max():.3f}",
        transform=ax.transAxes, fontsize=9, verticalalignment="top",
        bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.5))

save_fig("graph2_asr_confidence.png", "ASR Confidence Distribution")

# ==============================================================
# GRAPH 3 — Intent Classification Distribution (Bar Chart)
# ==============================================================
print("Generating Graph 3: Intent Distribution...")

intent_data = df[df["intent"].notna() & (df["intent"] != "PENDING_CONTINUATION")]
intent_counts = intent_data["intent"].value_counts()

fig, ax = plt.subplots(figsize=(10, 5))

bars = ax.bar(intent_counts.index, intent_counts.values,
              color=COLORS["accent"], edgecolor="white", alpha=0.85)

for bar, val in zip(bars, intent_counts.values):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2,
            str(val), ha="center", va="bottom", fontsize=10, fontweight="bold")

ax.set_xlabel("Intent Class", fontsize=12)
ax.set_ylabel("Count", fontsize=12)
ax.set_title("Intent Classification Distribution\n(All Recognised Intents)", fontsize=14, fontweight="bold")
ax.grid(axis="y", alpha=0.3)
plt.xticks(rotation=30, ha="right")

save_fig("graph3_intent_distribution.png", "Intent Distribution")

# ==============================================================
# GRAPH 4 — Intent Confidence Distribution (Histogram)
# ==============================================================
print("Generating Graph 4: Intent Confidence Distribution...")

conf_data = df["intent_confidence"].dropna()

fig, ax = plt.subplots(figsize=(9, 5))

ax.hist(conf_data, bins=20, color=COLORS["EXECUTE"], edgecolor="white", alpha=0.85)

ax.axvline(x=0.99, color=COLORS["EXECUTE"],  linestyle="--", linewidth=2, label="EXECUTE threshold (0.99)")
ax.axvline(x=0.95, color=COLORS["CONFIRM"],  linestyle="--", linewidth=2, label="CONFIRM threshold (0.95)")
ax.axvline(x=0.70, color=COLORS["CLARIFY"],  linestyle="--", linewidth=2, label="CLARIFY threshold (0.70)")

ax.set_xlabel("Intent Confidence Score", fontsize=12)
ax.set_ylabel("Number of Interactions", fontsize=12)
ax.set_title("BERT Intent Confidence Distribution", fontsize=14, fontweight="bold")
ax.legend(fontsize=10)
ax.grid(axis="y", alpha=0.3)

ax.text(0.02, 0.95, f"Mean: {conf_data.mean():.3f}\nStd: {conf_data.std():.3f}",
        transform=ax.transAxes, fontsize=9, verticalalignment="top",
        bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.5))

save_fig("graph4_intent_confidence.png", "Intent Confidence Distribution")

# ==============================================================
# GRAPH 5 — Execution Success Rate (Bar Chart)
# ==============================================================
print("Generating Graph 5: Execution Success Rate...")

total       = len(df)
executed    = int(df["executed"].sum())
not_exec    = total - executed
asr_reject  = len(df[df["safety_decision"] == "ASR_REJECT"])
clarify     = len(df[df["safety_decision"] == "CLARIFY"])
repeat      = len(df[df["safety_decision"] == "REPEAT"])
confirm     = len(df[df["safety_decision"] == "CONFIRM"])

categories  = ["Executed\n(EXECUTE)", "Clarified\n(CLARIFY)", "Repeated\n(REPEAT/ASR)", "Confirmed\n(CONFIRM)"]
values      = [executed, clarify, repeat + asr_reject, confirm]
bar_colors  = [COLORS["EXECUTE"], COLORS["CLARIFY"], COLORS["REPEAT"], COLORS["CONFIRM"]]

fig, ax = plt.subplots(figsize=(9, 5))

bars = ax.bar(categories, values, color=bar_colors, edgecolor="white", width=0.5)

for bar, val in zip(bars, values):
    pct = val / total * 100
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2,
            f"{val}\n({pct:.1f}%)", ha="center", va="bottom",
            fontsize=10, fontweight="bold")

ax.set_ylabel("Number of Interactions", fontsize=12)
ax.set_title("Command Execution Outcomes\n(Safety Layer Performance)", fontsize=14, fontweight="bold")
ax.grid(axis="y", alpha=0.3)
ax.set_ylim(0, max(values) * 1.25)

save_fig("graph5_execution_outcomes.png", "Execution Outcomes")

# ==============================================================
# GRAPH 6 — Safety Decision by Intent (Stacked Bar)
# ==============================================================
print("Generating Graph 6: Safety Decision by Intent...")

intent_safety = df[df["intent"].notna() & (df["intent"] != "PENDING_CONTINUATION")]
pivot = pd.crosstab(intent_safety["intent"], intent_safety["safety_decision"])

# Ensure all columns present
for col in ["EXECUTE", "CONFIRM", "CLARIFY", "REPEAT"]:
    if col not in pivot.columns:
        pivot[col] = 0

pivot = pivot[["EXECUTE", "CONFIRM", "CLARIFY", "REPEAT"]]

fig, ax = plt.subplots(figsize=(11, 6))

bottom = np.zeros(len(pivot))
for col in pivot.columns:
    ax.bar(pivot.index, pivot[col], bottom=bottom,
           label=col, color=COLORS.get(col, "#95a5a6"), edgecolor="white")
    bottom += pivot[col].values

ax.set_xlabel("Intent Class", fontsize=12)
ax.set_ylabel("Number of Interactions", fontsize=12)
ax.set_title("Safety Decision by Intent Class", fontsize=14, fontweight="bold")
ax.legend(title="Safety Decision", fontsize=10)
ax.grid(axis="y", alpha=0.3)
plt.xticks(rotation=30, ha="right")

save_fig("graph6_safety_by_intent.png", "Safety by Intent")

# ==============================================================
# GRAPH 7 — Interaction Type Breakdown (Pie Chart)
# ==============================================================
print("Generating Graph 7: Interaction Type Breakdown...")

type_counts = df["interaction_type"].value_counts()

fig, ax = plt.subplots(figsize=(7, 6))

type_colors = ["#3498db", "#e74c3c", "#2ecc71", "#f39c12"]

wedges, texts, autotexts = ax.pie(
    type_counts.values,
    labels=type_counts.index,
    autopct="%1.1f%%",
    colors=type_colors[:len(type_counts)],
    startangle=140,
    textprops={"fontsize": 12}
)

for at in autotexts:
    at.set_fontsize(11)
    at.set_fontweight("bold")

ax.set_title("Interaction Type Breakdown", fontsize=14, fontweight="bold", pad=20)

save_fig("graph7_interaction_types.png", "Interaction Types")

# ==============================================================
# GRAPH 8 — BERT vs TF-IDF Accuracy Comparison
# ==============================================================
print("Generating Graph 8: BERT vs TF-IDF Comparison...")

from core.nlu.bert_intent_classifier import BERTIntentClassifier
from core.nlu.intent_classifier import IntentClassifier
from sklearn.model_selection import train_test_split

try:
    dataset   = pd.read_csv(DATASET)
    texts     = dataset["sentence"].tolist()
    labels    = dataset["label"].tolist()

    _, X_test, _, y_test = train_test_split(
        texts, labels, test_size=0.2, stratify=labels, random_state=42
    )

    # BERT predictions
    bert_clf = BERTIntentClassifier(DATASET)
    bert_clf.load_model()
    bert_preds = [bert_clf.predict(t)[0] for t in X_test]
    bert_acc   = sum(p == g for p, g in zip(bert_preds, y_test)) / len(y_test)

    # TF-IDF predictions
    tfidf_clf = IntentClassifier(DATASET)
    tfidf_clf.train()
    tfidf_preds = [tfidf_clf.predict(t)[0] for t in X_test]
    tfidf_acc   = sum(p == g for p, g in zip(tfidf_preds, y_test)) / len(y_test)

    models      = ["TF-IDF\n(Baseline)", "BERT\n(Proposed)"]
    accuracies  = [tfidf_acc * 100, bert_acc * 100]
    bar_colors  = [COLORS["CLARIFY"], COLORS["EXECUTE"]]

    fig, ax = plt.subplots(figsize=(7, 5))

    bars = ax.bar(models, accuracies, color=bar_colors, width=0.4, edgecolor="white")

    for bar, val in zip(bars, accuracies):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                f"{val:.2f}%", ha="center", va="bottom",
                fontsize=13, fontweight="bold")

    ax.set_ylabel("Accuracy (%)", fontsize=12)
    ax.set_ylim(0, 110)
    ax.set_title("Intent Classification Accuracy\nTF-IDF Baseline vs BERT (Proposed System)",
                 fontsize=13, fontweight="bold")
    ax.grid(axis="y", alpha=0.3)
    ax.axhline(y=100, color="gray", linestyle="--", alpha=0.4)

    improvement = bert_acc - tfidf_acc
    ax.text(0.98, 0.05, f"Improvement: +{improvement*100:.2f}%",
            transform=ax.transAxes, fontsize=11, ha="right",
            bbox=dict(boxstyle="round", facecolor="#2ecc71", alpha=0.3))

    save_fig("graph8_bert_vs_tfidf.png", "BERT vs TF-IDF")

    print(f"  TF-IDF Accuracy : {tfidf_acc*100:.2f}%")
    print(f"  BERT Accuracy   : {bert_acc*100:.2f}%")
    print(f"  Improvement     : +{improvement*100:.2f}%")

except Exception as e:
    print(f"  Skipped Graph 8 (model comparison): {e}")

# ==============================================================
# PRINTED SUMMARY TABLE
# ==============================================================
print("")
print("=" * 60)
print("EVALUATION SUMMARY")
print("=" * 60)

total_interactions = len(df)
asr_valid          = df["asr_confidence"].notna().sum()
mean_asr           = df["asr_confidence"].mean()
mean_intent_conf   = df["intent_confidence"].mean()
execute_rate       = (df["safety_decision"] == "EXECUTE").sum() / total_interactions * 100
clarify_rate       = (df["safety_decision"] == "CLARIFY").sum() / total_interactions * 100
repeat_rate        = ((df["safety_decision"] == "REPEAT") | (df["safety_decision"] == "ASR_REJECT")).sum() / total_interactions * 100
confirm_rate       = (df["safety_decision"] == "CONFIRM").sum() / total_interactions * 100
exec_success       = df["executed"].sum() / total_interactions * 100

print(f"  Total Interactions     : {total_interactions}")
print(f"  Mean ASR Confidence    : {mean_asr:.4f}")
print(f"  Mean Intent Confidence : {mean_intent_conf:.4f}")
print(f"  Execution Rate         : {execute_rate:.1f}%")
print(f"  Clarification Rate     : {clarify_rate:.1f}%")
print(f"  Rejection Rate         : {repeat_rate:.1f}%")
print(f"  Confirmation Rate      : {confirm_rate:.1f}%")
print(f"  Overall Success Rate   : {exec_success:.1f}%")
print("")
print(f"  All graphs saved to: ./{OUTPUT_DIR}/")
print("=" * 60)