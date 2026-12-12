import pandas as pd

from pipeline.checks import run_all

v = run_all()
print(len(v), "violations")
if v:
    d = pd.DataFrame(v)
    print(d.groupby("rule").size().to_string())
    print(d.groupby("rule").head(4).to_string())
