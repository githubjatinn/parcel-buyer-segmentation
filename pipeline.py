# pipeline.py
# Jatin - Parcl Buyer Segmentation Project
# Real dataset - clients.csv + properties.csv merged

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.metrics import silhouette_score
from datetime import datetime
import matplotlib.pyplot as plt
import warnings
import os
import pickle

warnings.filterwarnings("ignore")

# load data 
clients = pd.read_csv("data/clients.csv")
properties = pd.read_csv("data/properties.csv")
print("clients shape:", clients.shape)
print("properties shape:", properties.shape)

# clean properties 
# remove rows with no client reference
properties = properties[properties["client_ref"].notna()].copy()

# clean sale_price - remove $ and commas
properties["sale_price"] = properties["sale_price"].str.replace("$", "", regex=False)
properties["sale_price"] = properties["sale_price"].str.replace(",", "", regex=False)
properties["sale_price"] = pd.to_numeric(properties["sale_price"], errors="coerce")

# aggregate properties per client 
# each client may have multiple properties
prop_agg = properties.groupby("client_ref").agg(
    total_properties=("listing_id", "count"),
    avg_sale_price=("sale_price", "mean"),
    total_spent=("sale_price", "sum"),
    avg_floor_area=("floor_area_sqft", "mean")
).reset_index()
prop_agg.columns = ["client_id", "total_properties", "avg_sale_price", "total_spent", "avg_floor_area"]

print("property aggregation done:", prop_agg.shape)

# merge clients with property data 
df = clients.merge(prop_agg, on="client_id", how="left")

# fill clients with no property data with 0
df["total_properties"] = df["total_properties"].fillna(0)
df["avg_sale_price"] = df["avg_sale_price"].fillna(0)
df["total_spent"] = df["total_spent"].fillna(0)
df["avg_floor_area"] = df["avg_floor_area"].fillna(0)

print("merged shape:", df.shape)

#cleaning
df.drop_duplicates(inplace=True)

# normalize text columns
for col in ["client_type", "gender", "country", "region", "acquisition_purpose", "referral_channel"]:
    df[col] = df[col].str.strip().str.title()

# standardize loan_applied to 0/1
df["loan_applied"] = df["loan_applied"].str.strip().str.title()
df["loan_applied_enc"] = (df["loan_applied"] == "Yes").astype(int)

print("missing values:")
print(df.isnull().sum())

#  feature engineering
# calculate age
def parse_dob(dob_str):
    for fmt in ["%m-%d-%Y", "%m/%d/%Y", "%m-%d-%y", "%m/%d/%y", "%-m/%d/%Y"]:
        try:
            return datetime.strptime(str(dob_str).strip(), fmt)
        except:
            continue
    return None

df["dob_parsed"] = df["date_of_birth"].apply(parse_dob)
today = datetime(2024, 1, 1)
df["age"] = df["dob_parsed"].apply(lambda x: int((today - x).days / 365) if x else None)
df["age"] = df["age"].fillna(df["age"].median()).astype(int)

print("age range:", df["age"].min(), "-", df["age"].max())

# encoding
df2 = df.copy()

le = LabelEncoder()
df2["client_type_enc"] = le.fit_transform(df2["client_type"])

ohe_cols = ["acquisition_purpose", "referral_channel", "gender"]
df2 = pd.get_dummies(df2, columns=ohe_cols, drop_first=False)

# select features
features = [
    "age",
    "satisfaction_score",
    "loan_applied_enc",
    "client_type_enc",
    "total_properties",
    "avg_sale_price",
    "total_spent",
    "avg_floor_area"
]

for col in df2.columns:
    if any(col.startswith(p) for p in ["acquisition_purpose_", "referral_channel_", "gender_"]):
        features.append(col)

X = df2[features].copy()
print("features used:", len(features))

# scaling
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# elbow method
print("running elbow method...")
inertias = []

for k in range(2, 11):
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    km.fit(X_scaled)
    inertias.append(km.inertia_)

os.makedirs("outputs", exist_ok=True)

plt.figure(figsize=(8, 4))
plt.plot(range(2, 11), inertias, marker="o", color="steelblue")
plt.title("Elbow Method")
plt.xlabel("K")
plt.ylabel("Inertia")
plt.grid(True)
plt.tight_layout()
plt.savefig("outputs/elbow_plot.png", dpi=150)
plt.close()
print("elbow plot saved")

# silhouette scores 
print("checking silhouette scores...")
sil_scores = []

for k in range(2, 11):
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = km.fit_predict(X_scaled)
    score = silhouette_score(X_scaled, labels)
    sil_scores.append(score)
    print(f"k={k} silhouette score: {round(score, 4)}")

plt.figure(figsize=(8, 4))
plt.plot(range(2, 11), sil_scores, marker="s", color="darkorange")
plt.title("Silhouette Scores")
plt.xlabel("K")
plt.ylabel("Score")
plt.grid(True)
plt.tight_layout()
plt.savefig("outputs/silhouette_plot.png", dpi=150)
plt.close()
print("silhouette plot saved")

#  final kmeans k=4 
print("fitting kmeans with k=4...")
kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
df["kmeans_cluster"] = kmeans.fit_predict(X_scaled)

#  hierarchical clustering 
print("fitting hierarchical clustering...")
hc = AgglomerativeClustering(n_clusters=4)
df["hierarchical_cluster"] = hc.fit_predict(X_scaled)

# label clusters 
summary = df.groupby("kmeans_cluster").agg(
    avg_age=("age", "mean"),
    avg_satisfaction=("satisfaction_score", "mean"),
    loan_rate=("loan_applied_enc", "mean"),
    avg_spent=("total_spent", "mean"),
    count=("client_id", "count")
).round(2)

print("\ncluster summary:")
print(summary)

# assign labels based on avg_spent (higher spend = luxury/global)
sorted_by_spend = summary.sort_values("avg_spent")
ids = sorted_by_spend.index.tolist()

label_map = {
    ids[0]: "First-Time Buyers",
    ids[1]: "Corporate Buyers",
    ids[2]: "Global Investors",
    ids[3]: "Luxury Investors"
}

df["segment_label"] = df["kmeans_cluster"].map(label_map)
print("\nsegment distribution:")
print(df["segment_label"].value_counts())

# save outputs 
df.to_csv("outputs/parcl_segmented.csv", index=False)
print("\nsegmented data saved")

with open("models/kmeans_model.pkl", "wb") as f:
    pickle.dump(kmeans, f)

with open("models/scaler.pkl", "wb") as f:
    pickle.dump(scaler, f)

print("models saved")
print("pipeline done!")
# --- dendrogram plot ---
print("generating dendrogram...")
from scipy.cluster.hierarchy import dendrogram, linkage

sample_data = X_scaled[:200]  # use 200 rows so it doesnt get too crowded
linked = linkage(sample_data, method="ward")

plt.figure(figsize=(12, 6))
dendrogram(
    linked,
    truncate_mode="level",
    p=5,
    leaf_rotation=90,
    leaf_font_size=8,
    color_threshold=0.7 * max(linked[:, 2])
)
plt.title("Hierarchical Clustering Dendrogram")
plt.xlabel("Buyers (sample of 200)")
plt.ylabel("Distance")
plt.tight_layout()
plt.savefig("outputs/dendrogram.png", dpi=150)
plt.close()
print("dendrogram saved")

# --- pca visualization ---
print("generating pca cluster plot...")
from sklearn.decomposition import PCA

pca = PCA(n_components=2)
X_pca = pca.fit_transform(X_scaled)

pca_df = pd.DataFrame({
    "PC1": X_pca[:, 0],
    "PC2": X_pca[:, 1],
    "Cluster": df["segment_label"]
})

colors = {
    "Corporate Buyers": "#2196F3",
    "First-Time Buyers": "#FF9800",
    "Luxury Investors": "#9C27B0",
    "Global Investors": "#4CAF50"
}

plt.figure(figsize=(10, 7))
for label, group in pca_df.groupby("Cluster"):
    plt.scatter(
        group["PC1"],
        group["PC2"],
        label=label,
        alpha=0.6,
        s=40,
        color=colors[label]
    )

plt.title("PCA - Buyer Segments Visualization")
plt.xlabel(f"Principal Component 1 ({round(pca.explained_variance_ratio_[0]*100, 1)}% variance)")
plt.ylabel(f"Principal Component 2 ({round(pca.explained_variance_ratio_[1]*100, 1)}% variance)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("outputs/pca_clusters.png", dpi=150)
plt.close()
print("pca plot saved")