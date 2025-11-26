# Run with:
#   python -m src_draft.test_script
# (Run this from the project root: applicant-dojo/)

from src.data_simulator import IndustrialDataSimulator
from src.data_processing import ingest_data, detect_anomalies, summarize_metrics

sim = IndustrialDataSimulator(seed=42)
batches = sim.get_batch_readings(num_batches=5, batch_duration=30)

# Your implementations handle the flaky data
clean_data = ingest_data(batches, validate=True)
#anomaly_data = detect_anomalies(clean_data, "temperature", method="zscore")
anomaly_data = detect_anomalies(clean_data, "temperature", method="zscore", threshold=1) # better for testing to confirm anomalies appear
metrics = summarize_metrics(anomaly_data, group_by="sensor")

print(clean_data.head())
print(anomaly_data[anomaly_data["is_anomaly"]].head())
print(metrics["temperature"])
