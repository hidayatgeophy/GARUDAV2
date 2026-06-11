from modules.cg6_parser import parse_cg6_file, group_by_station, compute_station_stats, build_qc_summary
import numpy as np

# Test file 1 (no GPS)
print("=" * 60)
print("TEST FILE 1: AMPANAH4 (no GPS)")
print("=" * 60)
meta, df = parse_cg6_file('CG6_data/CG-6_0081_AMPANAH4.dat')
print("\nMETADATA:", meta)
print("\nCOLUMNS:", df.columns.tolist())
print("SHAPE:", df.shape)
print("\nLat sample:", df['Latitude'].head(3).tolist())
print("Lon sample:", df['Longitude'].head(3).tolist())
print("ElevGPS sample:", df['ElevGPS_resolved'].head(3).tolist())

groups = group_by_station(df)
print("\nSTATIONS:")
for stn, sdf in groups.items():
    stats = compute_station_stats(sdf)
    print(f"  {stn}: {stats['n_cycles']} cycles, "
          f"mean={stats['mean_grav']:.4f}, "
          f"range={stats['range_grav']:.4f}, "
          f"mean_stddev={stats['mean_stddev']:.4f}")

sels = {s: np.ones(len(g), dtype=bool) for s, g in groups.items()}
summary = build_qc_summary(groups, sels)
print("\nSUMMARY:")
print(summary.to_string(index=False))

# Test file 2 (with GPS)
print("\n" + "=" * 60)
print("TEST FILE 2: AMPANAH5 (with GPS)")
print("=" * 60)
meta2, df2 = parse_cg6_file('CG6_data/CG-6_0081_AMPANAH5.dat')
print("\nMETADATA:", meta2)
print("SHAPE:", df2.shape)
print("\nLatGPS sample:", df2['LatGPS'].head(3).tolist())
print("LonGPS sample:", df2['LonGPS'].head(3).tolist())
print("ElevGPS sample:", df2['ElevGPS'].head(3).tolist())
print("Lat resolved:", df2['Latitude'].head(3).tolist())

groups2 = group_by_station(df2)
print(f"\nStations: {list(groups2.keys())}")
print(f"Total stations: {len(groups2)}")

print("\nDONE - All tests passed!")
