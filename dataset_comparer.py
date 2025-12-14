import json

def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return {
            item["id"]: item.get("choice")
            for item in json.load(f)
        }
def cls(choice):
    return 1 if choice == "Zaćma" else 0

a = load("/home/fgolas/Desktop/git/nuclear-cataract-benchmarking-utils/.tmp/Nuclear_Cataract_2025_10_25/labels-old.json")
b = load("/home/fgolas/Desktop/git/nuclear-cataract-benchmarking-utils/.tmp/Nuclear_Cataract_2025_10_25/labels-new.json")

ids = set(a) & set(b)

total = len(ids)
class_counts = {0: 0, 1: 0}
changed = 0
pos_to_neg = 0
neg_to_pos = 0

for i in ids:
    c1 = cls(a[i])
    c2 = cls(b[i])

    class_counts[c1] += 1

    if c1 != c2:
        changed += 1
        if c1 == 1 and c2 == 0:
            pos_to_neg += 1
        elif c1 == 0 and c2 == 1:
            neg_to_pos += 1

print({
    "total_items_compared": total,
    "class_0_count": class_counts[0],
    "class_1_count": class_counts[1],
    "changed_items": changed,
    "zaćma_to_negative": pos_to_neg,
    "negative_to_zaćma": neg_to_pos
})
