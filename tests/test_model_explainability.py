import numpy as np
from scripts.model_explainability import aggregate_transformed_importance

def test_one_hot_columns_are_aggregated_to_source_feature():
    names = ["num__Age", "cat__Geography_France", "cat__Geography_Germany", "cat__Gender_Male"]
    values = np.array([0.5, 0.2, 0.1, 0.2])
    result = aggregate_transformed_importance(names, values)
    assert result == {"Age": 0.5, "Geography": 0.30000000000000004, "Gender": 0.2}

def test_importance_order_is_descending():
    names = ["num__Age", "num__Balance"]
    result = aggregate_transformed_importance(names, [0.2, 0.8])
    assert list(result) == ["Balance", "Age"]

def test_customer_identifiers_are_not_added_by_aggregator():
    result = aggregate_transformed_importance(["num__Age"], [1.0])
    assert "CustomerId" not in result
    assert "Surname" not in result
