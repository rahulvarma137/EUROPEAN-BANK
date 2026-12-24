from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app.py"


def test_product_analysis_distinguishes_recorded_ownership_from_utilization():
    text = APP.read_text(encoding="utf-8")
    required = [
        "Product ownership & recorded product depth — not transaction utilization",
        "recorded product-count / ownership-depth comparison, not actual product utilization",
        "product identities, transactions, spend, usage frequency or last-used dates",
        "Card ownership is not card activation or spending",
        "NumOfProducts",
        "HasCrCard",
    ]
    for phrase in required:
        assert phrase.lower() in text.lower()


def test_card_retention_comparison_is_not_framed_as_causal_stickiness():
    text = APP.read_text(encoding="utf-8")
    assert "Card-owner retention gap" in text
    assert "Card-owner vs non-owner retention gap" in text
    assert "not a causal impact or a measure of card usage" in text
    assert '("Credit Card Stickiness"' not in text
    assert 'b.metric("Card ownership retention impact"' not in text


def test_dashboard_does_not_claim_transaction_level_product_utilization():
    text = APP.read_text(encoding="utf-8")
    assert "not transaction utilization" in text.lower()
    assert "no product names, transactions, usage frequency or spend" in text.lower()
    assert "product count is portfolio depth, not proof of product utilisation" in text.lower()
