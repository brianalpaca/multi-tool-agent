import pytest
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.agent import calculator, get_current_time, web_search_mock, summarize_text, dispatch_tool


def test_calculator_basic():
    assert calculator("2 + 2") == "4"


def test_calculator_sqrt():
    result = calculator("sqrt(144)")
    assert result == "12.0"


def test_calculator_power():
    assert calculator("2 ** 10") == "1024"


def test_calculator_bad_expression():
    result = calculator("import os")
    assert "Error" in result


def test_get_current_time_format():
    result = get_current_time()
    assert "UTC" in result
    assert len(result) > 10


def test_web_search_mock_contains_query():
    result = web_search_mock("machine learning")
    assert "machine learning" in result


def test_summarize_text():
    text = "The sky is blue. Grass is green. Water is wet. Fire is hot."
    result = summarize_text(text, max_bullets=2)
    lines = result.strip().split("\n")
    assert len(lines) == 2
    assert all(line.startswith("•") for line in lines)


def test_dispatch_unknown_tool():
    result = dispatch_tool("nonexistent_tool", {})
    assert "Unknown tool" in result


def test_dispatch_calculator():
    result = dispatch_tool("calculator", {"expression": "10 * 5"})
    assert result == "50"
