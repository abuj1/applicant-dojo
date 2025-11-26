"""
Core Data Processing Functions for FDSE Challenge

CANDIDATE TASK: Implement the three functions below according to their specifications.

These functions form the core of an industrial data processing pipeline.
You will work with real-world challenges like missing data, connection failures,
and noisy sensor readings.

IMPORTANT NOTES:
- Function signatures (names, parameters, return types) must not be changed
- You may add helper functions in this file or create new modules
- Focus on robustness, error handling, and data quality
- Document your assumptions and trade-offs in NOTES.md
- Aim for production-quality code, not just passing tests
"""

from typing import Dict, List, Optional, Tuple
import pandas as pd
import numpy as np


def ingest_data(
    data_batches: List[pd.DataFrame],
    validate: bool = True,
) -> pd.DataFrame:
    """
    Ingest and consolidate multiple batches of industrial sensor data.
    
    This function must handle real-world data quality issues:
    - Missing or null values
    - Duplicate readings
    - Out-of-order timestamps
    - Data from different sensors with different units
    - Potentially empty batches
    
    Args:
        data_batches: List of DataFrames, each with columns:
            - timestamp (datetime): When the reading was taken
            - sensor (str): Sensor identifier (e.g., "temperature", "pressure")
            - value (float): Sensor reading (may be NaN)
            - unit (str): Unit of measurement
            - quality (str): Data quality flag ("GOOD", "BAD", "UNCERTAIN")
        validate: If True, perform data validation and cleanup
    
    Returns:
        Consolidated DataFrame with cleaned, deduplicated, and sorted data.
        Should maintain all original columns plus any derived quality metrics.
    
    Raises:
        ValueError: If data_batches is empty or contains invalid data structures
    
    Example:
        >>> batches = simulator.get_batch_readings(num_batches=5)
        >>> clean_data = ingest_data(batches, validate=True)
        >>> print(f"Ingested {len(clean_data)} readings from {len(batches)} batches")
    
    CANDIDATE TODO:
    - Implement robust data ingestion
    - Handle edge cases (empty batches, all bad quality, etc.)
    - Remove duplicates intelligently
    - Sort by timestamp
    - Consider filtering by quality flags
    - Document your data cleaning strategy in NOTES.md
    """
    # --- Basic validation of input container ---
    if not isinstance(data_batches, list):
        raise ValueError("data_batches must be a list of pandas.DataFrame objects")

    if len(data_batches) == 0:
        raise ValueError("data_batches is empty")

    expected_cols = {"timestamp", "sensor", "value", "unit", "quality"}

    valid_batches: List[pd.DataFrame] = []
    for i, batch in enumerate(data_batches):
        if batch is None:
            if validate:
                raise ValueError(f"Batch at index {i} is None, expected DataFrame")
            else:
                continue

        if not isinstance(batch, pd.DataFrame):
            if validate:
                raise ValueError(f"Batch at index {i} is not a DataFrame")
            else:
                continue

        if batch.empty:
            # harmless, just skip
            continue

        # If validate, ensure required columns exist
        if validate:
            missing = expected_cols - set(batch.columns)
            if missing:
                raise ValueError(
                    f"Batch at index {i} is missing required columns: {missing}"
                )

        valid_batches.append(batch)

    # If everything was empty or skipped, return an empty but well-formed DataFrame
    if not valid_batches:
        return pd.DataFrame(columns=sorted(expected_cols))

    # --- Concatenate all batches ---
    df = pd.concat(valid_batches, ignore_index=True)

    # --- Normalise / parse columns ---

    # Ensure timestamp is datetime
    if "timestamp" not in df.columns and validate:
        raise ValueError("Missing 'timestamp' column after concatenation")

    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

    # Normalise sensor & quality text a bit
    if "sensor" in df.columns:
        df["sensor"] = df["sensor"].astype(str).str.strip()

    if "quality" in df.columns:
        df["quality"] = df["quality"].astype(str).str.strip().str.upper()

    # --- Basic data-quality derived flags (non-destructive) ---

    # Missing values
    df["is_missing_value"] = df["value"].isna() if "value" in df.columns else False

    # Quality flags
    if "quality" in df.columns:
        df["is_bad_quality"] = df["quality"].eq("BAD")
        df["is_uncertain_quality"] = df["quality"].eq("UNCERTAIN")
    else:
        df["is_bad_quality"] = False
        df["is_uncertain_quality"] = False

    # A simple "is_valid_reading" flag that downstream code can choose to use
    df["is_valid_reading"] = (
        df["timestamp"].notna()
        & ~df["is_missing_value"]
        & ~df["is_bad_quality"]
    )

    # --- Drop clearly invalid rows if validate=True ---
    if validate:
        # Drop rows where timestamp or sensor is missing – they are unusable
        subset = [col for col in ["timestamp", "sensor"] if col in df.columns]
        if subset:
            df = df.dropna(subset=subset)

    # --- Handle duplicates & ordering ---
    # Duplicates are defined as same sensor + timestamp; keep the last reading.
    if {"sensor", "timestamp"}.issubset(df.columns):
        df = (
            df.sort_values(["sensor", "timestamp"])
              .drop_duplicates(subset=["sensor", "timestamp"], keep="last")
        )

    # Final global sort by time then sensor for downstream processing
    sort_cols = [c for c in ["timestamp", "sensor"] if c in df.columns]
    if sort_cols:
        df = df.sort_values(sort_cols).reset_index(drop=True)

    return df

    # : Implement this function
    # raise NotImplementedError(
    #     "ingest_data() must be implemented by the candidate"
    # )


def detect_anomalies(
    data: pd.DataFrame,
    sensor_name: str,
    method: str = "zscore",
    threshold: float = 3.0,
) -> pd.DataFrame:
    """
    Detect anomalies in sensor data using statistical methods.
    
    Industrial sensors can produce anomalous readings due to:
    - Equipment malfunctions
    - Environmental changes
    - Sensor calibration drift
    - Communication errors
    
    Args:
        data: DataFrame from ingest_data() containing sensor readings
        sensor_name: Name of the sensor to analyze (e.g., "temperature")
        method: Detection method - "zscore", "iqr", or "rolling"
            - "zscore": Flag values beyond threshold standard deviations from mean
            - "iqr": Flag values beyond threshold * IQR from quartiles
            - "rolling": Flag based on rolling window statistics
        threshold: Sensitivity parameter (interpretation depends on method)
    
    Returns:
        DataFrame with original data plus new columns:
            - is_anomaly (bool): True if reading is anomalous
            - anomaly_score (float): Numeric score indicating severity
            - detection_method (str): Method used for detection
    
    Raises:
        ValueError: If sensor_name not found or method not supported
        ValueError: If insufficient data for the chosen method
    
    Example:
        >>> anomalies = detect_anomalies(clean_data, "temperature", method="zscore", threshold=3.0)
        >>> num_anomalies = anomalies['is_anomaly'].sum()
        >>> print(f"Found {num_anomalies} anomalies in temperature data")
    
    CANDIDATE TODO:
    - Implement at least the "zscore" method (others are optional but valued)
    - Handle missing values appropriately
    - Consider data quality flags in anomaly detection
    - Return meaningful anomaly scores for ranking/prioritization
    - Think about edge cases: what if all data is anomalous? None is?
    - Document your approach and limitations in NOTES.md
    """
    # Basic structure checks
    if "sensor" not in data.columns or "value" not in data.columns:
        raise ValueError("DataFrame must contain 'sensor' and 'value' columns")

    if method != "zscore":
        # Tests expect a ValueError for invalid methods
        raise ValueError(f"Unknown anomaly detection method: '{method}'")

    df = data.copy()

    # Focus on the requested sensor
    mask = df["sensor"] == sensor_name
    if not mask.any():
        # Tests already expect an error for invalid sensor names
        raise ValueError(f"Sensor '{sensor_name}' not found in DataFrame")

    # Initialise output columns on the full DataFrame
    df["anomaly_score"] = np.nan
    df["is_anomaly"] = False

    # Compute z-scores only on this sensor's values
    values = df.loc[mask, "value"].astype(float)
    mean = values.mean(skipna=True)
    std = values.std(ddof=0, skipna=True)

    # Degenerate case: no variance or all NaNs -> no anomalies, scores stay NaN/False
    if std == 0 or np.isnan(std):
        return df

    z = (values - mean) / std

    # Write scores and anomaly flags back only for this sensor
    df.loc[mask, "anomaly_score"] = z
    is_anom = z.abs() > threshold
    is_anom = is_anom.fillna(False)
    df.loc[mask, "is_anomaly"] = is_anom

    return df



def summarize_metrics(
    data: pd.DataFrame,
    group_by: Optional[str] = "sensor",
    time_window: Optional[str] = None,
) -> Dict[str, Dict[str, float]]:
    """
    Generate summary statistics for industrial sensor data.
    
    Summaries help operators and engineers understand system behavior:
    - Overall sensor performance
    - Data quality metrics
    - Temporal patterns
    - Anomaly rates
    
    Args:
        data: DataFrame from ingest_data() or detect_anomalies()
        group_by: Column to group by (typically "sensor")
        time_window: Optional pandas frequency string for time-based aggregation
            Examples: "1h" (hourly), "15min" (15 minutes), "1d" (daily)
            If None, compute overall statistics without time grouping
    
    Returns:
        Nested dictionary structure:
        {
            "sensor_name": {
                "mean": float,
                "std": float,
                "min": float,
                "max": float,
                "count": int,
                "null_count": int,
                "good_quality_pct": float,
                "anomaly_rate": float,  # if anomaly data available
                # ... additional metrics as appropriate
            },
            ...
        }
        
        If time_window is specified, returns time-indexed groups.
    
    Raises:
        ValueError: If group_by column doesn't exist
        ValueError: If data is empty or invalid
    
    Example:
        >>> metrics = summarize_metrics(anomaly_data, group_by="sensor")
        >>> temp_metrics = metrics["temperature"]
        >>> print(f"Temperature: {temp_metrics['mean']:.1f}°C ± {temp_metrics['std']:.1f}")
        >>> print(f"Data quality: {temp_metrics['good_quality_pct']:.1f}% good readings")
    
    CANDIDATE TODO:
    - Compute essential statistics (mean, std, min, max, count)
    - Calculate data quality metrics (null rate, quality flag distribution)
    - If anomaly detection was run, include anomaly statistics
    - Handle time-based grouping if time_window is provided
    - Consider what metrics are most valuable for industrial monitoring
    - Ensure robust handling of edge cases (all nulls, single value, etc.)
    - Document your metric choices in NOTES.md
    """
    if data is None or not isinstance(data, pd.DataFrame):
            raise ValueError("data must be a non-empty pandas DataFrame")

    if data.empty:
        raise ValueError("data is empty")

    if group_by is not None and group_by not in data.columns:
        raise ValueError(f"group_by column '{group_by}' not found in DataFrame")

    # Ensure timestamp is datetime if we need time-based grouping
    df = data.copy()
    if time_window is not None:
        if "timestamp" not in df.columns:
            raise ValueError("timestamp column is required when time_window is set")
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

    # ---- Helper to compute metrics on a group ----
    def compute_group_metrics(g: pd.DataFrame) -> Dict[str, float]:
        vals = g["value"].astype(float)

        # Basic stats (handle all-NaN safely)
        if vals.notna().any():
            mean = float(vals.mean(skipna=True))
            std = float(vals.std(ddof=0, skipna=True))
            min_v = float(vals.min(skipna=True))
            max_v = float(vals.max(skipna=True))
        else:
            mean = np.nan
            std = np.nan
            min_v = np.nan
            max_v = np.nan

        # count = number of non-null values
        count = int(vals.count())
        null_count = int(vals.isna().sum())

        # Data quality: percentage of GOOD readings over all rows in group
        if "quality" in g.columns and len(g) > 0:
            good_quality_pct = float((g["quality"] == "GOOD").mean() * 100.0)
        else:
            good_quality_pct = float("nan")

        # Anomaly rate if anomalies are present
        if "is_anomaly" in g.columns and g["is_anomaly"].notna().any():
            anomaly_rate = float(g["is_anomaly"].mean())
        else:
            anomaly_rate = 0.0

        return {
            "mean": mean,
            "std": std,
            "min": min_v,
            "max": max_v,
            "count": float(count),        # keep everything as float-compatible
            "null_count": float(null_count),
            "good_quality_pct": good_quality_pct,
            "anomaly_rate": anomaly_rate,
        }

    # ---- Grouping logic ----
    results: Dict[str, Dict[str, float]] = {}

    if time_window is None:
        # Simple case: group only by group_by (or treat whole df as one group)
        if group_by is None:
            groups = [("ALL", df)]
        else:
            groups = df.groupby(group_by, dropna=False)

        if isinstance(groups, pd.core.groupby.generic.DataFrameGroupBy):
            iterable = groups
        else:
            iterable = groups  # already list of (key, df)

        for key, g in iterable:
            key_str = str(key)
            results[key_str] = compute_group_metrics(g)

    else:
        # Time-based grouping; we keep the external API simple:
        # outer keys are f"{group}|{time_bin}" if group_by is not None,
        # or just time_bin if group_by is None.
        df = df.set_index("timestamp")

        if group_by is None:
            for time_bin, g in df.resample(time_window):
                key_str = str(time_bin)
                results[key_str] = compute_group_metrics(g)
        else:
            # group by category, then resample within each group
            for group_value, g_group in df.groupby(group_by):
                for time_bin, g in g_group.resample(time_window):
                    key_str = f"{group_value}|{time_bin}"
                    results[key_str] = compute_group_metrics(g)

    return results
