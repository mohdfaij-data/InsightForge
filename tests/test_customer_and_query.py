import pandas as pd

from customer.rfm import compute_rfm, segment_customers
from ai.query_engine import answer_question
from core.schema_detector import detect_schema


def test_compute_rfm(sales_df):
    rfm = compute_rfm(sales_df, "Customer_ID", "Order_Date", "Revenue")
    assert "recency" in rfm.columns
    assert "frequency" in rfm.columns
    assert "monetary" in rfm.columns
    assert len(rfm) == sales_df["Customer_ID"].nunique()


def test_segment_customers(sales_df):
    rfm = compute_rfm(sales_df, "Customer_ID", "Order_Date", "Revenue")
    segmented = segment_customers(rfm)
    assert "segment" in segmented.columns
    assert segmented["segment"].notna().all()


def test_rfm_empty_data():
    df = pd.DataFrame({"Customer_ID": [], "Order_Date": [], "Revenue": []})
    rfm = compute_rfm(df, "Customer_ID", "Order_Date", "Revenue")
    assert len(rfm) == 0


def test_query_engine_ranking(sales_df):
    schema = detect_schema(sales_df)
    result = answer_question("Which region has the highest revenue?", sales_df, schema)
    assert result.intent == "ranking"
    assert result.error is None


def test_query_engine_total(sales_df):
    schema = detect_schema(sales_df)
    result = answer_question("What is the total revenue?", sales_df, schema)
    assert result.intent == "total"
    assert "revenue" in result.answer.lower() or "Revenue" in result.answer


def test_query_engine_unrecognized(sales_df):
    schema = detect_schema(sales_df)
    result = answer_question("What is the meaning of life?", sales_df, schema)
    assert result.intent == "unknown"
    assert "can't determine" in result.answer.lower()


def test_query_engine_empty_question(sales_df):
    schema = detect_schema(sales_df)
    result = answer_question("", sales_df, schema)
    assert result.error == "empty_question"
