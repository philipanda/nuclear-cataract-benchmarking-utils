import pandas as pd
import json
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

corrected_labels_path = ".tmp/Nuclear_Cataract_2025_12_28/labels.json"
dataset_labels_path = ".tmp/Nuclear_Cataract_2025_10_25/labels.json"
errors_path = "errors_in_whole_dataset.csv"
hard_examples_path = "hard_examples.csv"

with open(dataset_labels_path, "r", encoding="utf-8") as f:
    labels = json.load(f)
with open(corrected_labels_path, "r", encoding="utf-8") as f:
    labels_corr = json.load(f)

labels_df = pd.DataFrame(labels)
labels_df["image_file"] = labels_df["image"].str.split("/").str[-1]
labels_df["updated_at"] = pd.to_datetime(labels_df["updated_at"])

labels_corr_df = pd.DataFrame(labels_corr)
labels_corr_df["image_file"] = labels_corr_df["image"].str.split("/").str[-1]
labels_corr_df["updated_at"] = pd.to_datetime(labels_corr_df["updated_at"])

df_errors = pd.read_csv(errors_path)
df_hard = pd.read_csv(hard_examples_path)
df_combined = pd.concat([df_errors, df_hard], ignore_index=True)

def plot_creation_times_from_df(df, title):
    df["image_file"] = df["Image Path"].str.split("/").str[-1]

    merged_full = labels_df.merge(
        df,
        left_on="image_file",
        right_on="image_file",
        how="left"
    )
    merged_full['csv_labeled'] = ~merged_full['Average Prediction Label Name'].isna()

    merged_full['date'] = merged_full['updated_at'].dt.date
    total_counts = merged_full.groupby('date').size()
    red_counts = merged_full[merged_full['csv_labeled']].groupby('date').size()
    red_counts = red_counts.reindex(total_counts.index, fill_value=0)

    merged_labels = labels_df.merge(
        labels_corr_df[["image_file", "choice", "updated_at"]],
        on="image_file",
        how="inner",
        suffixes=("_orig", "_corr")
    )
    merged_labels = merged_labels.rename(columns={"updated_at": "updated_at_orig"})
    merged_labels["changed"] = merged_labels["choice_orig"] != merged_labels["choice_corr"]
    merged_labels["date"] = merged_labels["updated_at_orig"].dt.date
    green_counts = merged_labels.groupby("date")["changed"].sum()
    green_counts = green_counts.reindex(total_counts.index, fill_value=0)

    csv_images = set(df["image_file"])
    changed_not_csv = merged_labels[(merged_labels["changed"]) & (~merged_labels["image_file"].isin(csv_images))]
    if not changed_not_csv.empty:
        print("Images changed but not in CSVs:")
        print(changed_not_csv[["image_file", "choice_orig", "choice_corr", "updated_at_orig", "updated_at_corr"]])

    x = range(len(total_counts))

    plt.figure(figsize=(14, 6))
    plt.bar(x, total_counts - red_counts, color='lightgray', bottom=red_counts, label='JSON only')
    plt.bar(x, red_counts, color='red', label='CSV-labeled')
    plt.bar(x, green_counts, color='none', edgecolor='green', label='Corrected', hatch='xx')

    for xi, red, total, green in zip(x, red_counts, total_counts, green_counts):
        percent = (red / total * 100) if total > 0 else 0
        offset = 0.5 if xi % 2 == 0 else 1.0
        plt.text(
            xi,
            total + offset,
            f"Total:{total}\nHard:{red}({percent:.1f}%)\nModified:{green}",
            ha='center',
            va='bottom',
            fontsize=10,
            rotation=45
        )

    plt.xlabel("Date")
    plt.ylabel("Number of images")
    plt.title(title)
    plt.xticks(x, [d.strftime('%Y-%m-%d') for d in total_counts.index], rotation=45)
    plt.legend()
    plt.tight_layout()
    plt.xlim(min(x)-0.5, max(x)+0.5)
    plt.show()

plot_creation_times_from_df(df_combined, "All evaluation errors + hard examples")
