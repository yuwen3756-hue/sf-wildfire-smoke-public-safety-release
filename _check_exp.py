from pathlib import Path
exp = Path("pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset")
print("exists:", exp.exists())
files = [str(p.relative_to(exp)) for p in exp.rglob("*") if p.is_file()]
print("Files:", files)
