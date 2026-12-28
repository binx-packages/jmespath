# Makes the documents of the benchmark: python3 files.py FOLDER
import json, os, sys

cities = ["Montréal", "Laval", "Québec", "Longueuil", "Gatineau"]
items = ["bagel", "latte", "poutine", "tourtière", "thé"]


def order(i):
    return {
        "id": i,
        "city": cities[i * 7 % 5],
        "paid": i % 3 != 0,
        "total": (i * 7919 % 20000 + 525) / 100,
        "lines": [{"item": items[(i + k) % 5], "qty": k + 1} for k in range(3)],
    }


for name, count in [("small", 2), ("large", 1000)]:
    with open(os.path.join(sys.argv[1], name + ".json"), "w") as f:
        json.dump({"shop": {"name": "Café", "address": {"city": "Montréal"}},
                   "orders": [order(i) for i in range(count)]}, f, ensure_ascii=False)
