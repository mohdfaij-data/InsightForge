import pandas as pd

from anomaly.anomaly_engine import run_anomaly_detection, recommend_method


def test_iqr_detects_spike():
    df = pd.DataFrame({"V": [10, 12, 11, 13, 10, 500]})
    anomalies = run_anomaly_detection(df, "V", method="IQR")
    assert len(anomalies) >= 1
    assert anomalies[0].severity in ("High", "Medium", "Low")


def test_zscore_no_anomalies_constant_series():
    df = pd.DataFrame({"V": [5] * 10})
    anomalies = run_anomaly_detection(df, "V", method="Z-Score")
    assert anomalies == []


def test_recommend_method_small_dataset():
    df = pd.DataFrame({"V": range(5)})
    assert recommend_method(df, "V") == "IQR"


def test_recommend_method_large_dataset():
    df = pd.DataFrame({"V": range(150)})
    assert recommend_method(df, "V") == "Isolation Forest"


def test_anomaly_missing_column_returns_empty():
    df = pd.DataFrame({"V": [1, 2, 3]})
    anomalies = run_anomaly_detection(df, "DoesNotExist", method="IQR")
    assert anomalies == []
