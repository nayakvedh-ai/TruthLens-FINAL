"""Run offline demonstration checks from phase2/: python run_tests.py"""
import csv
from main import reason

with open("test_set.csv", encoding="utf-8", newline="") as source:
    for row in csv.DictReader(source):
        reply, proof, _, _ = reason(row["query"])
        print(f"{proof['result']}: {row['query']} -> {reply}")
