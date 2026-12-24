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
MTTD_ms | 12.452
MTTC_ms | 35.06
rollback_rate | 1.0
crash_recoveries | 6
unauthorized_mutations | 0
trials_per_second | 22.252
peak_sampled_RSS_MiB | 111.191
cpu | AMD64 Family 25 Model 80 Stepping 0, AuthenticAMD
RAM_GiB | 7.346
os | Windows-10-10.0.26300-SP0
base_revision | 6f72b51e3b9ebb7af099fff9e05b4b55c66fc382
p50_ms | 24.073
p95_ms | 155.941
p99_ms | 157.589
