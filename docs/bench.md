# Tiny preset

Single worker on fresh SQLite databases. Times exclude schema setup. Throughput includes setup. Crash injection raises after the write and before commit. MTTC includes scripted review on successful cases. Memory sampled after each trial. Base revision identifies the checkout before adding the harness.

Metric | Value
---|---
preset | tiny
trials | 60
cases | ['login', 'identity', 'storage', 'export', 'tool', 'container', 'benign', 'bait', 'crash', 'rollback']
seeds | [42, 43, 44, 45, 46, 47]
recall | 1.0
false_positive_rate | 0.0
groundedness | 1.0
MTTD_ms | 15.056
MTTC_ms | 41.362
rollback_rate | 1.0
crash_recoveries | 6
unauthorized_mutations | 0
trials_per_second | 18.703
peak_sampled_RSS_MiB | 112.074
cpu | AMD64 Family 25 Model 80 Stepping 0, AuthenticAMD
RAM_GiB | 7.346
os | Windows-10-10.0.26300-SP0
base_revision | 1e0e86d8f0695d2165f9ce0ca898f85b30784f1a
p50_ms | 30.852
p95_ms | 192.416
p99_ms | 202.089
