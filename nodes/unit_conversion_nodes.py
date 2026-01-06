"""
Unit Conversion Nodes for ViPr

Provides comprehensive unit conversion capabilities across multiple domains:
- Distance/Length (common, nautical, archaic, astronomical)
- Time (standard, archaic, scientific)
- Weight/Mass (metric, imperial, troy, scientific)
- Temperature (standard and esoteric scales)
- Currency (static rates as of Q4 2025)
- Digital Storage (bytes to exabytes, binary and decimal)
- Network Speed (bps to Tbps, binary and decimal)
"""

from nodes.base import Node
from type_system import FloatType, StringType, ErrorType, TypedValue, create_error_value


# ============================================================================
# DISTANCE/LENGTH CONVERSIONS
# ============================================================================

# All distances normalized to meters
DISTANCE_UNITS = {
    # SI Units
    'meter': 1.0,
    'm': 1.0,
    'kilometer': 1000.0,
    'km': 1000.0,
    'centimeter': 0.01,
    'cm': 0.01,
    'millimeter': 0.001,
    'mm': 0.001,
    'micrometer': 1e-6,
    'μm': 1e-6,
    'nanometer': 1e-9,
    'nm': 1e-9,
    
    # Imperial/US
    'inch': 0.0254,
    'in': 0.0254,
    'foot': 0.3048,
    'ft': 0.3048,
    'yard': 0.9144,
    'yd': 0.9144,
    'mile': 1609.344,
    'mi': 1609.344,
    
    # Nautical
    'nautical mile': 1852.0,
    'nmi': 1852.0,
    'fathom': 1.8288,
    'cable': 185.2,
    
    # Archaic
    'furlong': 201.168,
    'chain': 20.1168,
    'rod': 5.0292,
    'perch': 5.0292,
    'league': 4828.032,
    'hand': 0.1016,
    'link': 0.201168,
    
    # Astronomical
    'light-year': 9.4607304725808e15,
    'ly': 9.4607304725808e15,
    'parsec': 3.0856775814913673e16,
    'pc': 3.0856775814913673e16,
    'astronomical unit': 1.495978707e11,
    'au': 1.495978707e11,
    'light-second': 299792458.0,
    'light-minute': 17987547480.0,
    
    # Scientific
    'angstrom': 1e-10,
    'Å': 1e-10,
    'planck length': 1.616255e-35,
    
    # Esoteric
    'smoot': 1.7018,  # Oliver R. Smoot's height
    'cubit': 0.4572,  # Biblical cubit
    'beard-second': 5e-9,  # Distance a beard grows in one second
    'sheppey': 1400.0,  # Closest distance at which sheep remain picturesque
    'potrzebie': 2.263348517438173e-3,  # MAD Magazine unit
}


class ConvertDistanceNode(Node):
    """Convert between distance/length units"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 200, 110, "Convert Distance")
        self.add_input("value", [FloatType()])
        self.add_input("from_unit", [StringType()])
        self.add_input("to_unit", [StringType()])
        self.add_output("result", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, value, from_unit, to_unit = self.get_inputs_safely(0, 1, 2, defaults=[0.0, 'meter', 'meter'])
        if error:
            self.values["result"] = error
            return
        
        from_unit = from_unit.lower().strip()
        to_unit = to_unit.lower().strip()
        
        if from_unit not in DISTANCE_UNITS:
            self.set_output_safely("result", 
                f"Unknown distance unit: '{from_unit}'", ErrorType())
            return
        
        if to_unit not in DISTANCE_UNITS:
            self.set_output_safely("result", 
                f"Unknown distance unit: '{to_unit}'", ErrorType())
            return
        
        # Convert to meters, then to target unit
        meters = value * DISTANCE_UNITS[from_unit]
        result = meters / DISTANCE_UNITS[to_unit]
        
        self.set_output_safely("result", result, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        value_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        from_unit_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'meter'")
        to_unit_var = variable_map.get(self.input_sockets[2].get('connected_to'), "'meter'")
        
        output_var = f"distance_result_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Convert Distance\n"
        code += f"{indent}DISTANCE_UNITS = {repr(DISTANCE_UNITS)}\n"
        code += f"{indent}{output_var} = ({value_var} * DISTANCE_UNITS[{from_unit_var}.lower()]) / DISTANCE_UNITS[{to_unit_var}.lower()]\n"
        
        return code


# ============================================================================
# TIME CONVERSIONS
# ============================================================================

# All times normalized to seconds
TIME_UNITS = {
    # Standard
    'second': 1.0,
    's': 1.0,
    'minute': 60.0,
    'min': 60.0,
    'hour': 3600.0,
    'h': 3600.0,
    'day': 86400.0,
    'd': 86400.0,
    'week': 604800.0,
    'wk': 604800.0,
    'month': 2629746.0,  # Average month (365.25/12 days)
    'year': 31557600.0,  # Julian year (365.25 days)
    'yr': 31557600.0,
    
    # Subdivisions
    'millisecond': 0.001,
    'ms': 0.001,
    'microsecond': 1e-6,
    'μs': 1e-6,
    'nanosecond': 1e-9,
    'ns': 1e-9,
    'picosecond': 1e-12,
    'ps': 1e-12,
    
    # Archaic
    'fortnight': 1209600.0,  # 14 days
    'score': 631152000.0,  # 20 years
    'decade': 315576000.0,  # 10 years
    'century': 3155760000.0,  # 100 years
    'millennium': 31557600000.0,  # 1000 years
    
    # Astronomical
    'sidereal day': 86164.0905,  # Earth's rotation relative to stars
    'sidereal year': 31558149.7635,  # Earth's orbit relative to stars
    'tropical year': 31556925.2,  # Season to season
    'lunar month': 2551442.976,  # Moon's orbital period
    
    # Scientific
    'planck time': 5.391247e-44,
    'jiffy': 1.0/60.0,  # 1/60th second (original physics definition)
    'shake': 1e-8,  # 10 nanoseconds (nuclear physics)
    'microfortnight': 1.2096,  # 1.2096 seconds
    'moment': 90.0,  # Medieval unit, 1/40th of an hour
    
    # Computing
    'clock cycle': 1e-9,  # Assuming 1 GHz
    'frame': 1.0/60.0,  # Assuming 60 FPS
}


class ConvertTimeNode(Node):
    """Convert between time units"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 200, 110, "Convert Time")
        self.add_input("value", [FloatType()])
        self.add_input("from_unit", [StringType()])
        self.add_input("to_unit", [StringType()])
        self.add_output("result", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, value, from_unit, to_unit = self.get_inputs_safely(0, 1, 2, defaults=[0.0, 'second', 'second'])
        if error:
            self.values["result"] = error
            return
        
        from_unit = from_unit.lower().strip()
        to_unit = to_unit.lower().strip()
        
        if from_unit not in TIME_UNITS:
            self.set_output_safely("result", 
                f"Unknown time unit: '{from_unit}'", ErrorType())
            return
        
        if to_unit not in TIME_UNITS:
            self.set_output_safely("result", 
                f"Unknown time unit: '{to_unit}'", ErrorType())
            return
        
        # Convert to seconds, then to target unit
        seconds = value * TIME_UNITS[from_unit]
        result = seconds / TIME_UNITS[to_unit]
        
        self.set_output_safely("result", result, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        value_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        from_unit_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'second'")
        to_unit_var = variable_map.get(self.input_sockets[2].get('connected_to'), "'second'")
        
        output_var = f"time_result_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Convert Time\n"
        code += f"{indent}TIME_UNITS = {repr(TIME_UNITS)}\n"
        code += f"{indent}{output_var} = ({value_var} * TIME_UNITS[{from_unit_var}.lower()]) / TIME_UNITS[{to_unit_var}.lower()]\n"
        
        return code


# ============================================================================
# WEIGHT/MASS CONVERSIONS
# ============================================================================

# All weights normalized to kilograms
WEIGHT_UNITS = {
    # SI Units
    'kilogram': 1.0,
    'kg': 1.0,
    'gram': 0.001,
    'g': 0.001,
    'milligram': 1e-6,
    'mg': 1e-6,
    'microgram': 1e-9,
    'μg': 1e-9,
    'metric ton': 1000.0,
    'tonne': 1000.0,
    't': 1000.0,
    
    # Imperial/US
    'pound': 0.45359237,
    'lb': 0.45359237,
    'ounce': 0.028349523125,
    'oz': 0.028349523125,
    'stone': 6.35029318,
    'st': 6.35029318,
    'ton': 907.18474,  # US short ton
    'long ton': 1016.0469088,  # Imperial ton
    'short ton': 907.18474,
    
    # Troy (precious metals)
    'troy ounce': 0.0311034768,
    'oz t': 0.0311034768,
    'troy pound': 0.3732417216,
    'lb t': 0.3732417216,
    'pennyweight': 0.00155517384,
    'dwt': 0.00155517384,
    
    # Apothecaries
    'grain': 6.479891e-5,
    'gr': 6.479891e-5,
    'dram': 0.0017718451953125,
    'dr': 0.0017718451953125,
    'scruple': 0.0012959782,
    
    # Precious stones
    'carat': 0.0002,
    'ct': 0.0002,
    
    # Scientific
    'slug': 14.593903,
    'planck mass': 2.176434e-8,
    'atomic mass unit': 1.66053906660e-27,
    'amu': 1.66053906660e-27,
    'dalton': 1.66053906660e-27,
    'Da': 1.66053906660e-27,
    
    # Ancient
    'talent': 26.0,  # Attic talent
    'mina': 0.431,  # Greek mina
    'shekel': 0.0114,  # Hebrew shekel
    
    # Esoteric
    'solar mass': 1.98847e30,  # Mass of the Sun
    'earth mass': 5.972168e24,
    'jupiter mass': 1.8982e27,
}


class ConvertWeightNode(Node):
    """Convert between weight/mass units"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 200, 110, "Convert Weight")
        self.add_input("value", [FloatType()])
        self.add_input("from_unit", [StringType()])
        self.add_input("to_unit", [StringType()])
        self.add_output("result", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, value, from_unit, to_unit = self.get_inputs_safely(0, 1, 2, defaults=[0.0, 'kilogram', 'kilogram'])
        if error:
            self.values["result"] = error
            return
        
        from_unit = from_unit.lower().strip()
        to_unit = to_unit.lower().strip()
        
        if from_unit not in WEIGHT_UNITS:
            self.set_output_safely("result", 
                f"Unknown weight unit: '{from_unit}'", ErrorType())
            return
        
        if to_unit not in WEIGHT_UNITS:
            self.set_output_safely("result", 
                f"Unknown weight unit: '{to_unit}'", ErrorType())
            return
        
        # Convert to kilograms, then to target unit
        kilograms = value * WEIGHT_UNITS[from_unit]
        result = kilograms / WEIGHT_UNITS[to_unit]
        
        self.set_output_safely("result", result, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        value_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        from_unit_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'kilogram'")
        to_unit_var = variable_map.get(self.input_sockets[2].get('connected_to'), "'kilogram'")
        
        output_var = f"weight_result_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Convert Weight\n"
        code += f"{indent}WEIGHT_UNITS = {repr(WEIGHT_UNITS)}\n"
        code += f"{indent}{output_var} = ({value_var} * WEIGHT_UNITS[{from_unit_var}.lower()]) / WEIGHT_UNITS[{to_unit_var}.lower()]\n"
        
        return code


# ============================================================================
# TEMPERATURE CONVERSIONS
# ============================================================================

class ConvertTemperatureNode(Node):
    """Convert between temperature scales (Celsius, Fahrenheit, Kelvin, Rankine, Réaumur, Delisle, Newton, Rømer)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 220, 110, "Convert Temperature")
        self.add_input("value", [FloatType()])
        self.add_input("from_scale", [StringType()])
        self.add_input("to_scale", [StringType()])
        self.add_output("result", [FloatType()])
        self._update_socket_positions()
    
    def _to_celsius(self, value, from_scale):
        """Convert any scale to Celsius"""
        scale = from_scale.lower().strip()
        
        if scale in ['celsius', 'c', '°c']:
            return value
        elif scale in ['fahrenheit', 'f', '°f']:
            return (value - 32.0) * 5.0 / 9.0
        elif scale in ['kelvin', 'k']:
            return value - 273.15
        elif scale in ['rankine', 'r', '°r']:
            return (value - 491.67) * 5.0 / 9.0
        elif scale in ['réaumur', 'reaumur', 'ré', 're']:
            return value * 5.0 / 4.0
        elif scale in ['delisle', 'de', '°de']:
            return 100.0 - value * 2.0 / 3.0
        elif scale in ['newton', 'n', '°n']:
            return value * 100.0 / 33.0
        elif scale in ['rømer', 'romer', 'rø', 'ro']:
            return (value - 7.5) * 40.0 / 21.0
        else:
            return None
    
    def _from_celsius(self, value, to_scale):
        """Convert Celsius to any scale"""
        scale = to_scale.lower().strip()
        
        if scale in ['celsius', 'c', '°c']:
            return value
        elif scale in ['fahrenheit', 'f', '°f']:
            return value * 9.0 / 5.0 + 32.0
        elif scale in ['kelvin', 'k']:
            return value + 273.15
        elif scale in ['rankine', 'r', '°r']:
            return (value + 273.15) * 9.0 / 5.0
        elif scale in ['réaumur', 'reaumur', 'ré', 're']:
            return value * 4.0 / 5.0
        elif scale in ['delisle', 'de', '°de']:
            return (100.0 - value) * 3.0 / 2.0
        elif scale in ['newton', 'n', '°n']:
            return value * 33.0 / 100.0
        elif scale in ['rømer', 'romer', 'rø', 'ro']:
            return value * 21.0 / 40.0 + 7.5
        else:
            return None
    
    def compute(self):
        error, value, from_scale, to_scale = self.get_inputs_safely(0, 1, 2, defaults=[0.0, 'Celsius', 'Celsius'])
        if error:
            self.values["result"] = error
            return
        
        # Convert to Celsius first
        celsius = self._to_celsius(value, from_scale)
        if celsius is None:
            self.set_output_safely("result", 
                f"Unknown temperature scale: '{from_scale}'", ErrorType())
            return
        
        # Convert from Celsius to target scale
        result = self._from_celsius(celsius, to_scale)
        if result is None:
            self.set_output_safely("result", 
                f"Unknown temperature scale: '{to_scale}'", ErrorType())
            return
        
        self.set_output_safely("result", result, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        value_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        from_scale_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'Celsius'")
        to_scale_var = variable_map.get(self.input_sockets[2].get('connected_to'), "'Celsius'")
        
        output_var = f"temp_result_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Convert Temperature\n"
        code += f"{indent}def _temp_to_celsius(value, from_scale):\n"
        code += f"{indent}    scale = from_scale.lower().strip()\n"
        code += f"{indent}    if scale in ['celsius', 'c', '°c']: return value\n"
        code += f"{indent}    elif scale in ['fahrenheit', 'f', '°f']: return (value - 32.0) * 5.0 / 9.0\n"
        code += f"{indent}    elif scale in ['kelvin', 'k']: return value - 273.15\n"
        code += f"{indent}    elif scale in ['rankine', 'r', '°r']: return (value - 491.67) * 5.0 / 9.0\n"
        code += f"{indent}    elif scale in ['réaumur', 'reaumur', 'ré', 're']: return value * 5.0 / 4.0\n"
        code += f"{indent}    elif scale in ['delisle', 'de', '°de']: return 100.0 - value * 2.0 / 3.0\n"
        code += f"{indent}    elif scale in ['newton', 'n', '°n']: return value * 100.0 / 33.0\n"
        code += f"{indent}    elif scale in ['rømer', 'romer', 'rø', 'ro']: return (value - 7.5) * 40.0 / 21.0\n"
        code += f"{indent}    return None\n"
        code += f"{indent}def _temp_from_celsius(value, to_scale):\n"
        code += f"{indent}    scale = to_scale.lower().strip()\n"
        code += f"{indent}    if scale in ['celsius', 'c', '°c']: return value\n"
        code += f"{indent}    elif scale in ['fahrenheit', 'f', '°f']: return value * 9.0 / 5.0 + 32.0\n"
        code += f"{indent}    elif scale in ['kelvin', 'k']: return value + 273.15\n"
        code += f"{indent}    elif scale in ['rankine', 'r', '°r']: return (value + 273.15) * 9.0 / 5.0\n"
        code += f"{indent}    elif scale in ['réaumur', 'reaumur', 'ré', 're']: return value * 4.0 / 5.0\n"
        code += f"{indent}    elif scale in ['delisle', 'de', '°de']: return (100.0 - value) * 3.0 / 2.0\n"
        code += f"{indent}    elif scale in ['newton', 'n', '°n']: return value * 33.0 / 100.0\n"
        code += f"{indent}    elif scale in ['rømer', 'romer', 'rø', 'ro']: return value * 21.0 / 40.0 + 7.5\n"
        code += f"{indent}    return None\n"
        code += f"{indent}{output_var} = _temp_from_celsius(_temp_to_celsius({value_var}, {from_scale_var}), {to_scale_var})\n"
        
        return code


# ============================================================================
# CURRENCY CONVERSIONS (Static rates as of Q4 2025)
# ============================================================================

# All currencies normalized to USD (rates as of December 2025)
CURRENCY_RATES = {
    # Major Currencies
    'USD': 1.0,
    'EUR': 1.09,  # Euro
    'GBP': 1.27,  # British Pound
    'JPY': 0.0067,  # Japanese Yen
    'CHF': 1.14,  # Swiss Franc
    'CAD': 0.71,  # Canadian Dollar
    'AUD': 0.64,  # Australian Dollar
    'NZD': 0.58,  # New Zealand Dollar
    'CNY': 0.138,  # Chinese Yuan
    
    # European
    'SEK': 0.096,  # Swedish Krona
    'NOK': 0.091,  # Norwegian Krone
    'DKK': 0.146,  # Danish Krone
    'PLN': 0.25,  # Polish Zloty
    'CZK': 0.043,  # Czech Koruna
    'HUF': 0.0027,  # Hungarian Forint
    'RON': 0.22,  # Romanian Leu
    'BGN': 0.56,  # Bulgarian Lev
    'HRK': 0.145,  # Croatian Kuna
    
    # Asian
    'KRW': 0.00071,  # South Korean Won
    'SGD': 0.75,  # Singapore Dollar
    'HKD': 0.129,  # Hong Kong Dollar
    'TWD': 0.031,  # Taiwan Dollar
    'THB': 0.029,  # Thai Baht
    'MYR': 0.223,  # Malaysian Ringgit
    'IDR': 0.000063,  # Indonesian Rupiah
    'PHP': 0.017,  # Philippine Peso
    'INR': 0.012,  # Indian Rupee
    'PKR': 0.0036,  # Pakistani Rupee
    'BDT': 0.0084,  # Bangladeshi Taka
    'VND': 0.000039,  # Vietnamese Dong
    
    # Americas
    'MXN': 0.049,  # Mexican Peso
    'BRL': 0.165,  # Brazilian Real
    'ARS': 0.00099,  # Argentine Peso
    'CLP': 0.001,  # Chilean Peso
    'COP': 0.00023,  # Colombian Peso
    'PEN': 0.264,  # Peruvian Sol
    
    # Middle East & Africa
    'TRY': 0.029,  # Turkish Lira
    'ILS': 0.28,  # Israeli Shekel
    'SAR': 0.267,  # Saudi Riyal
    'AED': 0.272,  # UAE Dirham
    'ZAR': 0.054,  # South African Rand
    'EGP': 0.02,  # Egyptian Pound
    'NGN': 0.00061,  # Nigerian Naira
    'KES': 0.0077,  # Kenyan Shilling
    
    # Oceania
    'FJD': 0.44,  # Fijian Dollar
    
    # Eastern Europe
    'RUB': 0.0099,  # Russian Ruble
    'UAH': 0.024,  # Ukrainian Hryvnia
    
    # Cryptocurrency (static as of Q4 2025)
    'BTC': 98500.0,  # Bitcoin
    'ETH': 3800.0,  # Ethereum
    'USDT': 1.0,  # Tether (stablecoin)
    'USDC': 1.0,  # USD Coin (stablecoin)
    
    # Precious Metals (per troy ounce in USD)
    'XAU': 2650.0,  # Gold
    'XAG': 31.5,  # Silver
    'XPT': 960.0,  # Platinum
    'XPD': 950.0,  # Palladium
    
    # Historical/Archaic (for fun - estimated modern equivalents)
    'Denarius': 3.5,  # Roman silver coin (based on silver content)
    'Ducat': 150.0,  # Venetian gold coin
    'Florin': 140.0,  # Medieval gold coin
    'Sovereign': 450.0,  # British gold coin
}


class ConvertCurrencyNode(Node):
    """Convert between currencies using Q4 2025 static exchange rates"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 200, 110, "Convert Currency")
        self.add_input("value", [FloatType()])
        self.add_input("from_currency", [StringType()])
        self.add_input("to_currency", [StringType()])
        self.add_output("result", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, value, from_currency, to_currency = self.get_inputs_safely(0, 1, 2, defaults=[0.0, 'USD', 'USD'])
        if error:
            self.values["result"] = error
            return
        
        from_currency_input = from_currency.strip()
        to_currency_input = to_currency.strip()
        
        # Create case-insensitive lookup
        currency_lookup = {k.upper(): k for k in CURRENCY_RATES.keys()}
        
        from_key = currency_lookup.get(from_currency_input.upper())
        to_key = currency_lookup.get(to_currency_input.upper())
        
        if not from_key:
            self.set_output_safely("result", 
                f"Unknown currency: '{from_currency_input}'", ErrorType())
            return
        
        if not to_key:
            self.set_output_safely("result", 
                f"Unknown currency: '{to_currency_input}'", ErrorType())
            return
        
        # Convert to USD, then to target currency
        usd = value * CURRENCY_RATES[from_key]
        result = usd / CURRENCY_RATES[to_key]
        
        self.set_output_safely("result", result, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        value_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        from_curr_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'USD'")
        to_curr_var = variable_map.get(self.input_sockets[2].get('connected_to'), "'USD'")
        
        output_var = f"currency_result_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Convert Currency (Q4 2025 rates)\n"
        code += f"{indent}CURRENCY_RATES = {repr(CURRENCY_RATES)}\n"
        code += f"{indent}{output_var} = ({value_var} * CURRENCY_RATES[{from_curr_var}.upper()]) / CURRENCY_RATES[{to_curr_var}.upper()]\n"
        
        return code


# ============================================================================
# DIGITAL STORAGE CONVERSIONS
# ============================================================================

# All storage normalized to bytes
# Note: Includes both binary (1024-based) and decimal (1000-based) units
STORAGE_UNITS = {
    # Base unit
    'byte': 1.0,
    'b': 1.0,
    'bytes': 1.0,
    
    # Binary (IEC standard - powers of 1024)
    'kibibyte': 1024.0,
    'kib': 1024.0,
    'mebibyte': 1048576.0,  # 1024^2
    'mib': 1048576.0,
    'gibibyte': 1073741824.0,  # 1024^3
    'gib': 1073741824.0,
    'tebibyte': 1099511627776.0,  # 1024^4
    'tib': 1099511627776.0,
    'pebibyte': 1125899906842624.0,  # 1024^5
    'pib': 1125899906842624.0,
    'exbibyte': 1152921504606846976.0,  # 1024^6
    'eib': 1152921504606846976.0,
    
    # Decimal (SI standard - powers of 1000, commonly used by drive manufacturers)
    'kilobyte': 1000.0,
    'kb': 1000.0,
    'megabyte': 1000000.0,  # 1000^2
    'mb': 1000000.0,
    'gigabyte': 1000000000.0,  # 1000^3
    'gb': 1000000000.0,
    'terabyte': 1000000000000.0,  # 1000^4
    'tb': 1000000000000.0,
    'petabyte': 1000000000000000.0,  # 1000^5
    'pb': 1000000000000000.0,
    'exabyte': 1000000000000000000.0,  # 1000^6
    'eb': 1000000000000000000.0,
    
    # Bits (8 bits = 1 byte)
    'bit': 0.125,
    'kilobit': 125.0,
    'kbit': 125.0,
    'megabit': 125000.0,
    'mbit': 125000.0,
    'gigabit': 125000000.0,
    'gbit': 125000000.0,
    'terabit': 125000000000.0,
    'tbit': 125000000000.0,
    
    # Legacy/Archaic
    'nibble': 0.5,  # 4 bits
    'word': 2.0,  # 16 bits (varies by architecture)
    'dword': 4.0,  # 32 bits
    'qword': 8.0,  # 64 bits
    'floppy': 1474560.0,  # 1.44 MB floppy disk
    'cd': 737280000.0,  # 700 MB CD
    'dvd': 4700000000.0,  # 4.7 GB DVD (single-layer)
    'blu-ray': 25000000000.0,  # 25 GB Blu-ray (single-layer)
}


class ConvertStorageNode(Node):
    """Convert between digital storage units"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 200, 110, "Convert Storage")
        self.add_input("value", [FloatType()])
        self.add_input("from_unit", [StringType()])
        self.add_input("to_unit", [StringType()])
        self.add_output("result", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, value, from_unit, to_unit = self.get_inputs_safely(0, 1, 2, defaults=[0.0, 'byte', 'byte'])
        if error:
            self.values["result"] = error
            return
        
        from_unit = from_unit.lower().strip()
        to_unit = to_unit.lower().strip()
        
        if from_unit not in STORAGE_UNITS:
            self.set_output_safely("result", 
                f"Unknown storage unit: '{from_unit}'", ErrorType())
            return
        
        if to_unit not in STORAGE_UNITS:
            self.set_output_safely("result", 
                f"Unknown storage unit: '{to_unit}'", ErrorType())
            return
        
        # Convert to bytes, then to target unit
        bytes_val = value * STORAGE_UNITS[from_unit]
        result = bytes_val / STORAGE_UNITS[to_unit]
        
        self.set_output_safely("result", result, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        value_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        from_unit_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'byte'")
        to_unit_var = variable_map.get(self.input_sockets[2].get('connected_to'), "'byte'")
        
        output_var = f"storage_result_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Convert Storage\n"
        code += f"{indent}STORAGE_UNITS = {repr(STORAGE_UNITS)}\n"
        code += f"{indent}{output_var} = ({value_var} * STORAGE_UNITS[{from_unit_var}.lower()]) / STORAGE_UNITS[{to_unit_var}.lower()]\n"
        
        return code


# ============================================================================
# NETWORK SPEED CONVERSIONS
# ============================================================================

# All speeds normalized to bits per second (bps)
SPEED_UNITS = {
    # Base unit
    'bps': 1.0,
    'bit/s': 1.0,
    'bits per second': 1.0,
    
    # Decimal (powers of 1000 - standard for network speeds)
    'kbps': 1000.0,
    'kilobit/s': 1000.0,
    'kilobits per second': 1000.0,
    'mbps': 1000000.0,
    'megabit/s': 1000000.0,
    'megabits per second': 1000000.0,
    'gbps': 1000000000.0,
    'gigabit/s': 1000000000.0,
    'gigabits per second': 1000000000.0,
    'tbps': 1000000000000.0,
    'terabit/s': 1000000000000.0,
    'terabits per second': 1000000000000.0,
    
    # Bytes per second (8x bits per second)
    'byte/s': 8.0,
    'bytes per second': 8.0,
    'kb/s': 8000.0,
    'kilobyte/s': 8000.0,
    'kilobytes per second': 8000.0,
    'mb/s': 8000000.0,
    'megabyte/s': 8000000.0,
    'megabytes per second': 8000000.0,
    'gb/s': 8000000000.0,
    'gigabyte/s': 8000000000.0,
    'gigabytes per second': 8000000000.0,
    'tb/s': 8000000000000.0,
    'terabyte/s': 8000000000000.0,
    'terabytes per second': 8000000000000.0,
    
    # Binary bytes per second (1024-based)
    'kib/s': 8192.0,
    'kibibyte/s': 8192.0,
    'mib/s': 8388608.0,
    'mebibyte/s': 8388608.0,
    'gib/s': 8589934592.0,
    'gibibyte/s': 8589934592.0,
    'tib/s': 8796093022208.0,
    'tebibyte/s': 8796093022208.0,
    
    # Legacy/Common abbreviations
    'kbit/s': 1000.0,
    'mbit/s': 1000000.0,
    'gbit/s': 1000000000.0,
    
    # Historical/Archaic
    'baud': 1.0,  # Simplified: 1 baud ≈ 1 bps (varies with modulation)
    'modem 56k': 56000.0,  # 56k modem
    'modem 28.8k': 28800.0,  # 28.8k modem
    'isdn': 128000.0,  # ISDN line (2 x 64 kbps)
    't1': 1544000.0,  # T1 line
    't3': 44736000.0,  # T3 line
    'ethernet': 10000000.0,  # 10 Mbps Ethernet
    'fast ethernet': 100000000.0,  # 100 Mbps Fast Ethernet
    'gigabit ethernet': 1000000000.0,  # 1 Gbps Gigabit Ethernet
    'usb 2.0': 480000000.0,  # USB 2.0 (480 Mbps)
    'usb 3.0': 5000000000.0,  # USB 3.0 (5 Gbps)
    'usb 3.1': 10000000000.0,  # USB 3.1 (10 Gbps)
    'thunderbolt': 10000000000.0,  # Thunderbolt 1/2 (10 Gbps)
    'thunderbolt 3': 40000000000.0,  # Thunderbolt 3 (40 Gbps)
}


class ConvertSpeedNode(Node):
    """Convert between network/data transfer speed units"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 200, 110, "Convert Speed")
        self.add_input("value", [FloatType()])
        self.add_input("from_unit", [StringType()])
        self.add_input("to_unit", [StringType()])
        self.add_output("result", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, value, from_unit, to_unit = self.get_inputs_safely(0, 1, 2, defaults=[0.0, 'bps', 'bps'])
        if error:
            self.values["result"] = error
            return
        
        from_unit = from_unit.lower().strip()
        to_unit = to_unit.lower().strip()
        
        if from_unit not in SPEED_UNITS:
            self.set_output_safely("result", 
                f"Unknown speed unit: '{from_unit}'", ErrorType())
            return
        
        if to_unit not in SPEED_UNITS:
            self.set_output_safely("result", 
                f"Unknown speed unit: '{to_unit}'", ErrorType())
            return
        
        # Convert to bps, then to target unit
        bps_val = value * SPEED_UNITS[from_unit]
        result = bps_val / SPEED_UNITS[to_unit]
        
        self.set_output_safely("result", result, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        value_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        from_unit_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'bps'")
        to_unit_var = variable_map.get(self.input_sockets[2].get('connected_to'), "'bps'")
        
        output_var = f"speed_result_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Convert Speed\n"
        code += f"{indent}SPEED_UNITS = {repr(SPEED_UNITS)}\n"
        code += f"{indent}{output_var} = ({value_var} * SPEED_UNITS[{from_unit_var}.lower()]) / SPEED_UNITS[{to_unit_var}.lower()]\n"
        
        return code


# ============================================================================
# HELPER NODES FOR LISTING AVAILABLE UNITS
# ============================================================================

class ListDistanceUnitsNode(Node):
    """List all available distance units"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 60, "List Distance Units")
        self.add_output("units", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        units_list = ', '.join(sorted(set(DISTANCE_UNITS.keys())))
        self.set_output_safely("units", units_list, StringType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        output_var = f"distance_units_{id(self)}"
        variable_map[id(self)] = output_var
        
        units_list = ', '.join(sorted(set(DISTANCE_UNITS.keys())))
        code = f"{indent}{output_var} = '{units_list}'\n"
        return code


class ListTimeUnitsNode(Node):
    """List all available time units"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 60, "List Time Units")
        self.add_output("units", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        units_list = ', '.join(sorted(set(TIME_UNITS.keys())))
        self.set_output_safely("units", units_list, StringType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        output_var = f"time_units_{id(self)}"
        variable_map[id(self)] = output_var
        
        units_list = ', '.join(sorted(set(TIME_UNITS.keys())))
        code = f"{indent}{output_var} = '{units_list}'\n"
        return code


class ListWeightUnitsNode(Node):
    """List all available weight units"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 60, "List Weight Units")
        self.add_output("units", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        units_list = ', '.join(sorted(set(WEIGHT_UNITS.keys())))
        self.set_output_safely("units", units_list, StringType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        output_var = f"weight_units_{id(self)}"
        variable_map[id(self)] = output_var
        
        units_list = ', '.join(sorted(set(WEIGHT_UNITS.keys())))
        code = f"{indent}{output_var} = '{units_list}'\n"
        return code


class ListTemperatureScalesNode(Node):
    """List all available temperature scales"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 220, 60, "List Temperature Scales")
        self.add_output("scales", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        scales = "Celsius, Fahrenheit, Kelvin, Rankine, Réaumur, Delisle, Newton, Rømer"
        self.set_output_safely("scales", scales, StringType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        output_var = f"temp_scales_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}{output_var} = 'Celsius, Fahrenheit, Kelvin, Rankine, Réaumur, Delisle, Newton, Rømer'\n"
        return code


class ListCurrenciesNode(Node):
    """List all available currencies"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 60, "List Currencies")
        self.add_output("currencies", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        currencies_list = ', '.join(sorted(CURRENCY_RATES.keys()))
        self.set_output_safely("currencies", currencies_list, StringType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        output_var = f"currencies_{id(self)}"
        variable_map[id(self)] = output_var
        
        currencies_list = ', '.join(sorted(CURRENCY_RATES.keys()))
        code = f"{indent}{output_var} = '{currencies_list}'\n"
        return code


class ListStorageUnitsNode(Node):
    """List all available storage units"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 200, 60, "List Storage Units")
        self.add_output("units", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        # Group units by category for readability
        units = "Binary: byte, KiB, MiB, GiB, TiB, PiB, EiB | Decimal: KB, MB, GB, TB, PB, EB | Bits: bit, Kbit, Mbit, Gbit, Tbit | Legacy: nibble, word, dword, qword, floppy, CD, DVD, Blu-ray"
        self.set_output_safely("units", units, StringType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        output_var = f"storage_units_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}{output_var} = 'Binary: byte, KiB, MiB, GiB, TiB, PiB, EiB | Decimal: KB, MB, GB, TB, PB, EB | Bits: bit, Kbit, Mbit, Gbit, Tbit | Legacy: nibble, word, dword, qword, floppy, CD, DVD, Blu-ray'\n"
        return code


class ListSpeedUnitsNode(Node):
    """List all available speed units"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 200, 60, "List Speed Units")
        self.add_output("units", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        # Group units by category for readability
        units = "Bits/s: bps, Kbps, Mbps, Gbps, Tbps | Bytes/s: byte/s, KB/s, MB/s, GB/s, TB/s | Binary: KiB/s, MiB/s, GiB/s, TiB/s | Legacy: baud, modem 56k, T1, Ethernet, USB 2.0/3.0/3.1, Thunderbolt"
        self.set_output_safely("units", units, StringType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        output_var = f"speed_units_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}{output_var} = 'Bits/s: bps, Kbps, Mbps, Gbps, Tbps | Bytes/s: byte/s, KB/s, MB/s, GB/s, TB/s | Binary: KiB/s, MiB/s, GiB/s, TiB/s | Legacy: baud, modem 56k, T1, Ethernet, USB 2.0/3.0/3.1, Thunderbolt'\n"
        return code
