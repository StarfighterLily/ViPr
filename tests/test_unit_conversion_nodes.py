"""
Tests for unit conversion nodes (distance, time, weight, temperature, currency)
"""

import pytest
from type_system import TypedValue, FloatType, StringType, ErrorType
from nodes.unit_conversion_nodes import (
    ConvertDistanceNode, ConvertTimeNode, ConvertWeightNode,
    ConvertTemperatureNode, ConvertCurrencyNode,
    ListDistanceUnitsNode, ListTimeUnitsNode, ListWeightUnitsNode,
    ListTemperatureScalesNode, ListCurrenciesNode,
    DISTANCE_UNITS, TIME_UNITS, WEIGHT_UNITS, CURRENCY_RATES
)


def set_test_input(node, input_index, value, value_type=None):
    """Helper to mock a connected input for testing"""
    if not isinstance(value, TypedValue):
        if value_type is None:
            # Infer type
            if isinstance(value, float):
                value_type = FloatType()
            elif isinstance(value, str):
                value_type = StringType()
        value = TypedValue(value, value_type)
    
    class MockNode:
        def __init__(self, val):
            self.values = {"value": val}
    
    mock_source = MockNode(value)
    node.input_sockets[input_index]['connection'] = {
        'source_node': mock_source,
        'source_socket': {'name': 'value'}
    }


# ============================================================================
# DISTANCE CONVERSION TESTS
# ============================================================================

def test_distance_meter_to_kilometer():
    node = ConvertDistanceNode(0, 0)
    set_test_input(node, 0, 1000.0, FloatType())
    set_test_input(node, 1, "meter", StringType())
    set_test_input(node, 2, "kilometer", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 1.0) < 1e-6


def test_distance_mile_to_kilometer():
    node = ConvertDistanceNode(0, 0)
    set_test_input(node, 0, 1.0, FloatType())
    set_test_input(node, 1, "mile", StringType())
    set_test_input(node, 2, "kilometer", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 1.609344) < 1e-6


def test_distance_inch_to_centimeter():
    node = ConvertDistanceNode(0, 0)
    set_test_input(node, 0, 1.0, FloatType())
    set_test_input(node, 1, "inch", StringType())
    set_test_input(node, 2, "centimeter", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 2.54) < 1e-6


def test_distance_light_year_to_meter():
    node = ConvertDistanceNode(0, 0)
    set_test_input(node, 0, 1.0, FloatType())
    set_test_input(node, 1, "light-year", StringType())
    set_test_input(node, 2, "meter", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert result.value > 9e15  # ~9.46e15 meters


def test_distance_smoot_to_meter():
    """Test esoteric unit: smoot"""
    node = ConvertDistanceNode(0, 0)
    set_test_input(node, 0, 1.0, FloatType())
    set_test_input(node, 1, "smoot", StringType())
    set_test_input(node, 2, "meter", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 1.7018) < 1e-6


def test_distance_unknown_unit():
    node = ConvertDistanceNode(0, 0)
    set_test_input(node, 0, 1.0, FloatType())
    set_test_input(node, 1, "nonexistent", StringType())
    set_test_input(node, 2, "meter", StringType())
    node.compute()
    
    result = node.values["result"]
    assert result.is_error()


def test_distance_case_insensitive():
    node = ConvertDistanceNode(0, 0)
    set_test_input(node, 0, 1.0, FloatType())
    set_test_input(node, 1, "METER", StringType())
    set_test_input(node, 2, "KiLoMeTeR", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 0.001) < 1e-9


# ============================================================================
# TIME CONVERSION TESTS
# ============================================================================

def test_time_hour_to_second():
    node = ConvertTimeNode(0, 0)
    set_test_input(node, 0, 1.0, FloatType())
    set_test_input(node, 1, "hour", StringType())
    set_test_input(node, 2, "second", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 3600.0) < 1e-6


def test_time_fortnight_to_day():
    """Test archaic unit: fortnight"""
    node = ConvertTimeNode(0, 0)
    set_test_input(node, 0, 1.0, FloatType())
    set_test_input(node, 1, "fortnight", StringType())
    set_test_input(node, 2, "day", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 14.0) < 1e-6


def test_time_microfortnight_to_second():
    """Test esoteric unit: microfortnight (1.2096 seconds)"""
    node = ConvertTimeNode(0, 0)
    set_test_input(node, 0, 1.0, FloatType())
    set_test_input(node, 1, "microfortnight", StringType())
    set_test_input(node, 2, "second", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 1.2096) < 1e-6


def test_time_shake_to_nanosecond():
    """Test scientific unit: shake (10 nanoseconds)"""
    node = ConvertTimeNode(0, 0)
    set_test_input(node, 0, 1.0, FloatType())
    set_test_input(node, 1, "shake", StringType())
    set_test_input(node, 2, "nanosecond", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 10.0) < 1e-6


def test_time_year_to_day():
    node = ConvertTimeNode(0, 0)
    set_test_input(node, 0, 1.0, FloatType())
    set_test_input(node, 1, "year", StringType())
    set_test_input(node, 2, "day", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 365.25) < 1e-6


# ============================================================================
# WEIGHT CONVERSION TESTS
# ============================================================================

def test_weight_kilogram_to_pound():
    node = ConvertWeightNode(0, 0)
    set_test_input(node, 0, 1.0, FloatType())
    set_test_input(node, 1, "kilogram", StringType())
    set_test_input(node, 2, "pound", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 2.20462) < 1e-3


def test_weight_troy_ounce_to_gram():
    """Test precious metals unit: troy ounce"""
    node = ConvertWeightNode(0, 0)
    set_test_input(node, 0, 1.0, FloatType())
    set_test_input(node, 1, "troy ounce", StringType())
    set_test_input(node, 2, "gram", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 31.1034768) < 1e-3


def test_weight_grain_to_milligram():
    """Test archaic unit: grain"""
    node = ConvertWeightNode(0, 0)
    set_test_input(node, 0, 1.0, FloatType())
    set_test_input(node, 1, "grain", StringType())
    set_test_input(node, 2, "milligram", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 64.79891) < 1e-3


def test_weight_carat_to_gram():
    """Test precious stones unit: carat"""
    node = ConvertWeightNode(0, 0)
    set_test_input(node, 0, 1.0, FloatType())
    set_test_input(node, 1, "carat", StringType())
    set_test_input(node, 2, "gram", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 0.2) < 1e-6


def test_weight_stone_to_kilogram():
    """Test British unit: stone"""
    node = ConvertWeightNode(0, 0)
    set_test_input(node, 0, 1.0, FloatType())
    set_test_input(node, 1, "stone", StringType())
    set_test_input(node, 2, "kilogram", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 6.35029318) < 1e-3


# ============================================================================
# TEMPERATURE CONVERSION TESTS
# ============================================================================

def test_temperature_celsius_to_fahrenheit():
    node = ConvertTemperatureNode(0, 0)
    set_test_input(node, 0, 0.0, FloatType())
    set_test_input(node, 1, "Celsius", StringType())
    set_test_input(node, 2, "Fahrenheit", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 32.0) < 1e-6


def test_temperature_fahrenheit_to_celsius():
    node = ConvertTemperatureNode(0, 0)
    set_test_input(node, 0, 212.0, FloatType())
    set_test_input(node, 1, "Fahrenheit", StringType())
    set_test_input(node, 2, "Celsius", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 100.0) < 1e-6


def test_temperature_kelvin_to_celsius():
    node = ConvertTemperatureNode(0, 0)
    set_test_input(node, 0, 273.15, FloatType())
    set_test_input(node, 1, "Kelvin", StringType())
    set_test_input(node, 2, "Celsius", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 0.0) < 1e-6


def test_temperature_rankine_to_fahrenheit():
    """Test scientific scale: Rankine"""
    node = ConvertTemperatureNode(0, 0)
    set_test_input(node, 0, 491.67, FloatType())
    set_test_input(node, 1, "Rankine", StringType())
    set_test_input(node, 2, "Fahrenheit", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 32.0) < 1e-6


def test_temperature_reaumur_to_celsius():
    """Test esoteric scale: Réaumur"""
    node = ConvertTemperatureNode(0, 0)
    set_test_input(node, 0, 80.0, FloatType())
    set_test_input(node, 1, "Réaumur", StringType())
    set_test_input(node, 2, "Celsius", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 100.0) < 1e-6


def test_temperature_delisle_to_celsius():
    """Test esoteric scale: Delisle"""
    node = ConvertTemperatureNode(0, 0)
    set_test_input(node, 0, 150.0, FloatType())
    set_test_input(node, 1, "Delisle", StringType())
    set_test_input(node, 2, "Celsius", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 0.0) < 1e-6


def test_temperature_newton_to_celsius():
    """Test esoteric scale: Newton"""
    node = ConvertTemperatureNode(0, 0)
    set_test_input(node, 0, 33.0, FloatType())
    set_test_input(node, 1, "Newton", StringType())
    set_test_input(node, 2, "Celsius", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 100.0) < 1e-6


def test_temperature_romer_to_celsius():
    """Test esoteric scale: Rømer"""
    node = ConvertTemperatureNode(0, 0)
    set_test_input(node, 0, 60.0, FloatType())
    set_test_input(node, 1, "Rømer", StringType())
    set_test_input(node, 2, "Celsius", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 100.0) < 1e-6


# ============================================================================
# CURRENCY CONVERSION TESTS
# ============================================================================

def test_currency_usd_to_eur():
    node = ConvertCurrencyNode(0, 0)
    set_test_input(node, 0, 100.0, FloatType())
    set_test_input(node, 1, "USD", StringType())
    set_test_input(node, 2, "EUR", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    # EUR is ~1.09 USD, so 100 USD = ~91.74 EUR
    assert 85 < result.value < 95


def test_currency_gbp_to_usd():
    node = ConvertCurrencyNode(0, 0)
    set_test_input(node, 0, 100.0, FloatType())
    set_test_input(node, 1, "GBP", StringType())
    set_test_input(node, 2, "USD", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    # GBP is ~1.27 USD, so 100 GBP = ~127 USD
    assert 120 < result.value < 135


def test_currency_btc_to_usd():
    """Test cryptocurrency: Bitcoin"""
    node = ConvertCurrencyNode(0, 0)
    set_test_input(node, 0, 1.0, FloatType())
    set_test_input(node, 1, "BTC", StringType())
    set_test_input(node, 2, "USD", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    # BTC is ~98500 USD per the Q4 2025 rates
    assert 90000 < result.value < 110000


def test_currency_xau_gold_to_usd():
    """Test precious metal: Gold"""
    node = ConvertCurrencyNode(0, 0)
    set_test_input(node, 0, 1.0, FloatType())
    set_test_input(node, 1, "XAU", StringType())
    set_test_input(node, 2, "USD", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    # XAU is ~2650 USD per troy ounce
    assert 2500 < result.value < 2800


def test_currency_denarius_to_usd():
    """Test historical currency: Roman Denarius"""
    node = ConvertCurrencyNode(0, 0)
    set_test_input(node, 0, 1.0, FloatType())
    set_test_input(node, 1, "Denarius", StringType())
    set_test_input(node, 2, "USD", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert 3 < result.value < 4


def test_currency_case_insensitive():
    node = ConvertCurrencyNode(0, 0)
    set_test_input(node, 0, 100.0, FloatType())
    set_test_input(node, 1, "usd", StringType())
    set_test_input(node, 2, "eur", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()


# ============================================================================
# LIST HELPER NODE TESTS
# ============================================================================

def test_list_distance_units():
    node = ListDistanceUnitsNode(0, 0)
    node.compute()
    
    result = node.values["units"]
    assert not result.is_error()
    assert "meter" in result.value
    assert "kilometer" in result.value
    assert "mile" in result.value
    assert "smoot" in result.value


def test_list_time_units():
    node = ListTimeUnitsNode(0, 0)
    node.compute()
    
    result = node.values["units"]
    assert not result.is_error()
    assert "second" in result.value
    assert "fortnight" in result.value
    assert "microfortnight" in result.value


def test_list_weight_units():
    node = ListWeightUnitsNode(0, 0)
    node.compute()
    
    result = node.values["units"]
    assert not result.is_error()
    assert "kilogram" in result.value
    assert "pound" in result.value
    assert "carat" in result.value


def test_list_temperature_scales():
    node = ListTemperatureScalesNode(0, 0)
    node.compute()
    
    result = node.values["scales"]
    assert not result.is_error()
    assert "Celsius" in result.value
    assert "Fahrenheit" in result.value
    assert "Réaumur" in result.value


def test_list_currencies():
    node = ListCurrenciesNode(0, 0)
    node.compute()
    
    result = node.values["currencies"]
    assert not result.is_error()
    assert "USD" in result.value
    assert "EUR" in result.value
    assert "BTC" in result.value


# ============================================================================
# CODE GENERATION TESTS
# ============================================================================

def test_distance_code_generation():
    node = ConvertDistanceNode(0, 0)
    code = node.generate_code(0, {})
    assert "DISTANCE_UNITS" in code
    assert "distance_result_" in code


def test_time_code_generation():
    node = ConvertTimeNode(0, 0)
    code = node.generate_code(0, {})
    assert "TIME_UNITS" in code
    assert "time_result_" in code


def test_weight_code_generation():
    node = ConvertWeightNode(0, 0)
    code = node.generate_code(0, {})
    assert "WEIGHT_UNITS" in code
    assert "weight_result_" in code


def test_temperature_code_generation():
    node = ConvertTemperatureNode(0, 0)
    code = node.generate_code(0, {})
    assert "_temp_to_celsius" in code
    assert "_temp_from_celsius" in code
    assert "temp_result_" in code


def test_currency_code_generation():
    node = ConvertCurrencyNode(0, 0)
    code = node.generate_code(0, {})
    assert "CURRENCY_RATES" in code
    assert "currency_result_" in code


# ============================================================================
# EDGE CASES AND ERROR HANDLING
# ============================================================================

def test_distance_zero_conversion():
    node = ConvertDistanceNode(0, 0)
    set_test_input(node, 0, 0.0, FloatType())
    set_test_input(node, 1, "meter", StringType())
    set_test_input(node, 2, "kilometer", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert result.value == 0.0


def test_temperature_absolute_zero():
    node = ConvertTemperatureNode(0, 0)
    set_test_input(node, 0, 0.0, FloatType())
    set_test_input(node, 1, "Kelvin", StringType())
    set_test_input(node, 2, "Celsius", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - (-273.15)) < 1e-6


def test_currency_roundtrip():
    """Test that converting A->B->A gives original value"""
    node1 = ConvertCurrencyNode(0, 0)
    set_test_input(node1, 0, 100.0, FloatType())
    set_test_input(node1, 1, "USD", StringType())
    set_test_input(node1, 2, "EUR", StringType())
    node1.compute()
    
    eur_value = node1.values["result"].value
    
    node2 = ConvertCurrencyNode(0, 0)
    set_test_input(node2, 0, eur_value, FloatType())
    set_test_input(node2, 1, "EUR", StringType())
    set_test_input(node2, 2, "USD", StringType())
    node2.compute()
    
    result = node2.values["result"]
    assert not result.is_error()
    assert abs(result.value - 100.0) < 1e-6


def test_distance_abbreviations():
    """Test that abbreviations work"""
    node = ConvertDistanceNode(0, 0)
    set_test_input(node, 0, 1000.0, FloatType())
    set_test_input(node, 1, "m", StringType())  # Abbreviation
    set_test_input(node, 2, "km", StringType())  # Abbreviation
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    assert abs(result.value - 1.0) < 1e-6


def test_negative_values():
    """Test that negative values are handled correctly"""
    node = ConvertTemperatureNode(0, 0)
    set_test_input(node, 0, -40.0, FloatType())
    set_test_input(node, 1, "Celsius", StringType())
    set_test_input(node, 2, "Fahrenheit", StringType())
    node.compute()
    
    result = node.values["result"]
    assert not result.is_error()
    # -40°C = -40°F (interesting coincidence!)
    assert abs(result.value - (-40.0)) < 1e-6
