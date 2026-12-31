"""Cross-tabulates the three grading columns in the SUSTech-SYSU label file."""
import glob, pandas as pd
for f in glob.glob("**/*.csv", recursive=True):
    if "drlabels" in f.lower():
        g = pd.read_csv(f).iloc[:, 2:5]; g.columns = ["ICDR", "AAO", "Scottish"]
        for a, b in (("ICDR", "AAO"), ("ICDR", "Scottish"), ("AAO", "Scottish")):
            print("\n", pd.crosstab(g[a], g[b]).to_string())
