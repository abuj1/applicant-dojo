# Implementation Notes

**Candidate Name:** Boulus Abu Joudom \
**Date:** 26.11.2025 \
**Time Spent:** 1.75-2 hours 

---

## 📝 Summary

The goal was to implement a small but robust data-processing pipeline similar to what one would build for a real industrial client. I focused on clear, defensive implementations that solve the core problems without unnecessary complexity:

- Reliable ingestion of partially flaky, multi-batch industrial sensor data  
- Lightweight anomaly detection based on z-scores  
- High-signal summary metrics operators could use directly  

All functions are written in a minimal, explicit, and targeted towards correctness.

---

## ✅ Completed

List what you successfully implemented:

- [x] `ingest_data()` - basic functionality
- [x] `ingest_data()` - deduplication
- [x] `ingest_data()` - sorting
- [x] `ingest_data()` - validation
- [x] `detect_anomalies()` - zscore method
- [ ] `detect_anomalies()` - additional methods (iqr/rolling)
- [x] `summarize_metrics()` - basic statistics
- [x] `summarize_metrics()` - quality metrics
- [ ] `summarize_metrics()` - time windowing
- [x] Additional tests beyond exposed tests

---

## 🤔 Assumptions & Design Decisions

Document key assumptions and why you made certain design choices.

### Data Ingestion
- **Assumption 1:** deduplication is based on (`sensor`, `timestamp`)
  - **Rationale:** These fields naturally define unique readings.
        Latest row wins.
  - **Alternative:** Deduplicate using all columns, but that may
        preserve stale data.

- **Assumption 2:** Keep non-GOOD quality rows but flag them
  - **Rationale:** BAD/UNCERTAIN readings still contain diagnostic
        value.
  - **Alternative:** Drop BAD rows entirely, but that hides sensor
        failures.

### Anomaly Detection
- **Method choice:** Only z-score was implemented for clarity and
    interpretability.
-   **Threshold handling:**
    -   Degenerate cases (std=0 or all NaN) disable anomalies
        gracefully.
    -   Non-anomalous NaNs remain NaN in anomaly score.
- **Missing data:** NaN values never trigger anomalies (treated as non-anomalous but appear in metrics).
-   **Debugging threshold:**
    For debugging I used **z-score threshold = 1.0** in my local script
    to surface anomalies for visual verification.
    In production I'd use **2.5--3.0** to reduce false positives.



### Metrics Summarization
-   **Metrics:** mean, std, min, max, count, null_count,
    good_quality_pct, anomaly_rate
-   **Rationale:** These are high-signal metrics operators actually
    use.
-   **Aggregation:** Default grouping by sensor; basic time-window
    support included.

---

## ⚠️ Known Limitations

### Edge Cases Not Fully Handled

1. **All values for a sensor are NaN**
   - **Impact:** Summary statistics return NaN and anomaly detection disables itself. This may hide the fact that a sensor has stopped reporting meaningful data.
   - **Workaround:** Could return a clearer “sensor offline / no valid readings” indicator in the metrics summary.

2. **No unit harmonization across batches**
   - **Impact:** If upstream systems send temperature in mixed units (°C/°F, kPa/bar), the pipeline treats them as comparable, which may distort anomaly detection and summaries.
   - **Workaround:** Introduce a unit-normalization map per sensor type before ingestion.

3. **Simplified time-window grouping**
   - **Impact:** The current resampling logic works but is not optimized for sparse or irregular data. Gaps in data can lead to empty or misleading time buckets.
   - **Workaround:** Extend the grouping to include explicit gap handling, forward-filling, or interpolation rules.

### Performance Considerations

- **Large datasets:** The current approach loads all batches into memory and concatenates them. Works well for moderate dataset sizes; for millions of rows, chunked ingestion or PyArrow could improve scalability.
- **Memory usage:** Pandas operations such as full `concat`, `groupby`, and `resample` can become memory-intensive for very large datasets; no streaming support implemented.

---

## 🚀 Next Steps

If you had more time, what would you improve or add?

### Priority 1: Rolling Window Anomaly Detection
- **What:** Add rolling-window z-score or IQR detection for smoother anomaly detection in drifting or vibrating systems.
- **Why:** More realistic for industrial drift, vibration analysis, and detecting transient anomalies that single-point z-score may miss.
- **Estimated effort:** ~1–2 hours.

### Priority 2: Sensor Unit Harmonization
- **What:** Normalize units across batches (e.g., °C/°F, kPa/bar, mm/s/in/s).
- **Why:** Real industrial data streams frequently mix units, which can distort anomaly detection and summary statistics if left unhandled.
- **Estimated effort:** ~1 hour with a static unit-conversion map.

### Priority 3: Smarter Quality Handling
- **What:** Introduce different weights or rules for BAD vs UNCERTAIN quality flags.
- **Why:** BAD readings may indicate hardware failure, while UNCERTAIN often signals temporary communication issues; distinguishing them improves operator insight.
- **Estimated effort:** ~45 minutes.

### Additional Features
- Per-sensor adaptive anomaly thresholds  
- Sensor health scoring (based on variance, uptime, quality flags)  
- Integration with ONNX inference for predictive maintenance or early failure prediction  

### Testing & Validation
- More complete tests for:
  - time-windowed summaries  
  - multiple anomaly detection methods  
  - mixed quality patterns  
  - extremely sparse datasets  
- Add input schema validation tests  
- Add performance tests for large datasets  

---

## ❓ Questions for the Team

List any clarifying questions or areas where you'd like feedback.

1. **Deduplication strategy:** What is the preferred “truth source” when resolving duplicates — conservative (keep everything) or aggressive (timestamp + sensor)?

2. **Operator preference:** Should anomaly detection favor fewer false positives (strict threshold) or early warnings (more sensitive threshold)?

3. **Long-term aggregation:** Are weekly/monthly summary metrics or rolling historical windows expected in production?


---

## 💡 Interesting Challenges

What did you find most interesting or challenging about this exercise?

- **Most challenging:** Designing ingestion logic that is strict enough to catch malformed data but permissive enough to keep diagnostic information (BAD/UNCERTAIN rows).
- **Most interesting:** Implementing anomaly detection in a way that is tightly scoped per sensor and produces interpretable metrics.
- **Learned:** The qualitative patterns of the simulator’s synthetic data and how quality flags propagate through the pipeline.


---

## 🔧 Development Environment

Document your setup for reproducibility.

- **Python version:** 3.12.4  
- **OS:** Windows 11  
- **Editor/IDE:** VS Code  
- **Additional tools:** VS Code Markdown preview, pytest, Python venv 
---

## 📚 References

Any resources you consulted (documentation, articles, etc.).

- Pandas documentation for groupby, resample
- NumPy documentation for statistics
- Basic statistical anomaly detection references like:
  - Statistical background on z-scores (Khan Academy): \
    https://www.khanacademy.org/math/statistics-probability/modeling-distributions-of-data/z-scores/a/z-scores-review
  
- Pytest documentation  
- Python datetime handling doc

---

## 💭 Final Thoughts

Any additional context you want reviewers to know.

- I kept the implementation small, robust, and easy to extend for later.  
- I also made a deliberate use of AI tools to refine explanations and improve efficiency, while still aiming to be in charge of the codebase, similar to how I would work as a FDSE at Forgis. In a realistic time-limited environment at work this will also reflect how I would deliver an initial iteration to a real industrial client.

---

**Thank you for the opportunity!** I look forward to discussing this implementation.
