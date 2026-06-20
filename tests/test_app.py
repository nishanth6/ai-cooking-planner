import os
import json
import pytest
from unittest.mock import patch, MagicMock
from app import generate_meal_plan

@patch("os.environ.get")
@patch("app.genai.Client")
def test_generate_meal_plan_success(mock_client_class, mock_env_get):
    # Mock environment variable
    mock_env_get.return_value = "fake_api_key"
    
    # Mock client and response
    mock_client_instance = MagicMock()
    mock_client_class.return_value = mock_client_instance
    
    mock_response = MagicMock()
    mock_result = {
        "meal_plan": "Breakfast: Oatmeal\nLunch: Salad\nDinner: Pasta",
        "grocery_list": "- Oats\n- Lettuce\n- Pasta",
        "substitutions": "Quinoa instead of Oats",
        "budget_logic": "Pasta is cheap."
    }
    mock_response.text = json.dumps(mock_result)
    mock_client_instance.models.generate_content.return_value = mock_response
    
    result = generate_meal_plan("Busy schedule", "Vegan", "$20")
    
    assert "meal_plan" in result
    assert result["meal_plan"] == mock_result["meal_plan"]
    assert result["grocery_list"] == mock_result["grocery_list"]
    assert result["substitutions"] == mock_result["substitutions"]
    assert result["budget_logic"] == mock_result["budget_logic"]

@patch("os.environ.get")
def test_generate_meal_plan_missing_api_key(mock_env_get):
    mock_env_get.return_value = None
    with pytest.raises(ValueError, match="GEMINI_API_KEY environment variable is missing."):
        generate_meal_plan("Busy", "None", "$10")
