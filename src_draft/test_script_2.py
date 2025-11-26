# Run with:
#   python -m src_draft.test_script_2
# (Run this from the project root: applicant-dojo/)

from src.data_simulator import IndustrialDataSimulator
from src.data_processing import ingest_data, detect_anomalies, summarize_metrics


def main():
    print("\n=== Forgis Applicant Boulus Abu Joudom — Pipeline Sanity Check ===\n")

    # 1. Simulate data
    sim = IndustrialDataSimulator(seed=42)
    batches = sim.get_batch_readings(num_batches=5, batch_duration=30)

    print(f"Generated {len(batches)} batches of simulated readings.")
    
    # 2. Ingest & clean
    clean = ingest_data(batches, validate=True)
    print(f"Ingested {len(clean)} total rows after cleaning.\n")

    # 3. Detect anomalies for a specific sensor
    # Use threshold=1.0 to force some anomalies for visual confirmation
    anomaly_data = detect_anomalies(clean, "temperature", method="zscore", threshold=1.0)

    num_anoms = anomaly_data["is_anomaly"].sum()
    print(f"Detected {num_anoms} anomalies in 'temperature' using z-score threshold=1.0.\n")

    # Show a small preview of anomalies
    if num_anoms > 0:
        print("Sample anomalies:")
        print(
            anomaly_data.loc[anomaly_data["is_anomaly"], 
                             ["timestamp", "sensor", "value", "anomaly_score"]]
            .head(5)
            .to_string(index=False)
        )
    else:
        print("No anomalies detected.\n")

    # 4. Summaries per sensor
    metrics = summarize_metrics(anomaly_data, group_by="sensor")

    print("\n=== Sensor Summary: Temperature ===")
    temp = metrics["temperature"]

    for k, v in temp.items():
        print(f"{k:>16}: {v}")

    print("\n=== Done ===\n")


if __name__ == "__main__":
    main()
