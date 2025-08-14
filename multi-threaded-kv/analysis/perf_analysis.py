import pandas as pd
import matplotlib.pyplot as plt

import sys
if len(sys.argv) < 2:
    print("Usage: python analysis/perf_analysis.py <results.csv>")
    sys.exit(1)

csv_path = sys.argv[1]
df = pd.read_csv(csv_path)

# Latency stats by op
lat = df.groupby("op")["latency_ms"].describe()
print(lat)

# Latency CDF
for op, sub in df.groupby("op"):
    sub = sub.sort_values("latency_ms")
    sub["cdf"] = (range(1, len(sub) + 1)) / len(sub)
    plt.figure()
    plt.plot(sub["latency_ms"].values, sub["cdf"].values)
    plt.xlabel("Latency (ms)")
    plt.ylabel("CDF")
    plt.title(f"Latency CDF - {op}")
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.savefig(f"latency_cdf_{op}.png", dpi=160)

# Throughput over time
ts = pd.to_datetime(df["timestamp"])
df["t"] = ts.dt.floor("S")
tps = df.groupby("t").size()
plt.figure()
plt.plot(tps.index, tps.values)
plt.xlabel("Time (s)")
plt.ylabel("Requests per second")
plt.title("Throughput over time")
plt.grid(True, which="both", linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig("throughput.png", dpi=160)
