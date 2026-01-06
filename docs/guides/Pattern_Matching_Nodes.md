# Pattern Matching Nodes

## Overview

ViPr now includes 8 advanced pattern matching nodes that go beyond basic regex, providing sophisticated string comparison, fuzzy matching, template extraction, and sequence analysis capabilities.

## New Nodes

### 1. Levenshtein Distance
**Category:** Pattern Matching  
**Inputs:** String 1, String 2  
**Outputs:** distance (Int)

Calculates the edit distance between two strings (minimum number of single-character edits needed to transform one string into another).

**Example Use Cases:**
- Spell checking and correction
- DNA sequence comparison
- Fuzzy text matching
- Plagiarism detection

**Example:**
- "kitten" → "sitting" = 3 operations (k→s, e→i, insert 'g')
- "saturday" → "sunday" = 3 operations

---

### 2. Similarity Score
**Category:** Pattern Matching  
**Inputs:** String 1, String 2, Method (String)  
**Outputs:** score (Float, 0.0-1.0)

Calculates similarity between two strings using various algorithms:
- `"ratio"`: Python's SequenceMatcher ratio (default)
- `"jaro"`: Jaro similarity
- `"jaro_winkler"`: Jaro-Winkler similarity (bonus for common prefix)
- `"levenshtein_normalized"`: Normalized Levenshtein distance (1 - distance/max_length)

**Example Use Cases:**
- Duplicate detection
- Name matching across datasets
- Search ranking
- Record linkage

**Tips:**
- Jaro-Winkler is excellent for names (gives bonus for matching prefixes)
- Ratio is good for general text comparison
- Levenshtein_normalized is best for spell checking

---

### 3. Fuzzy Match
**Category:** Pattern Matching  
**Inputs:** String, Pattern, Threshold (Float 0.0-1.0)  
**Outputs:** matches (Bool), score (Float)

Matches a string against a pattern with tolerance for errors. Uses case-insensitive matching.

**Example Use Cases:**
- Forgiving user input validation
- Search with typo tolerance
- Approximate string matching
- Voice-to-text correction

**Example:**
- Text: "hello world", Pattern: "helo world", Threshold: 0.8 → matches=True, score=0.95

**Tips:**
- Use threshold 0.8-0.9 for typo tolerance
- Use threshold 0.6-0.7 for more lenient matching
- Lower threshold = more false positives

---

### 4. Wildcard Match
**Category:** Pattern Matching  
**Inputs:** String, Pattern (String with * and ?)  
**Outputs:** matches (Bool)

Glob-style pattern matching:
- `*` matches zero or more characters
- `?` matches exactly one character

**Example Use Cases:**
- File path matching
- Simple pattern filters
- User-friendly search patterns
- Configuration file matching

**Examples:**
- "document.txt" matches "*.txt" → True
- "file123.log" matches "file???.log" → True
- "test_file_01.py" matches "test_*_??.py" → True

---

### 5. Template Extract
**Category:** Pattern Matching  
**Inputs:** Text, Template (String with {placeholders})  
**Outputs:** matches (Bool), data (Dict)

Extracts structured data from text using templates with `{named}` placeholders.

**Example Use Cases:**
- Log parsing
- Data extraction from structured text
- Email parsing
- Configuration file reading
- Sensor data parsing

**Examples:**
```
Text: "User: alice, Age: 25"
Template: "User: {username}, Age: {age}"
Output: {"username": "alice", "age": "25"}

Text: "Error at line 42 in file main.py"
Template: "Error at line {line} in file {filename}"
Output: {"line": "42", "filename": "main.py"}
```

**Tips:**
- Placeholders must be alphanumeric (e.g., `{name}`, `{value1}`)
- Template must have at least one placeholder
- Extracted values are always strings (convert with String To Int/Float if needed)

---

### 6. Sequence Pattern
**Category:** Pattern Matching  
**Inputs:** Sequence (Array/String), Pattern (Array/String with wildcards)  
**Outputs:** matches (Bool), groups (Array)

Matches sequences with wildcards:
- `"*"` matches zero or more elements
- `"?"` matches exactly one element

**Example Use Cases:**
- Array pattern matching
- Protocol message validation
- Event sequence detection
- Time series pattern matching

**Examples:**
```
Sequence: [1, 2, 3, 4, 5]
Pattern: [1, "*", 5]
→ matches=True, groups=[[2, 3, 4]]

Sequence: "hello"
Pattern: "h*o"
→ matches=True, groups=[['e', 'l', 'l']]
```

---

### 7. Contains Pattern
**Category:** Pattern Matching  
**Inputs:** Text, Patterns (Array), Case Sensitive (Bool)  
**Outputs:** found (Bool), matched_pattern (String)

Checks if text contains any of multiple patterns. Returns the first matching pattern.

**Example Use Cases:**
- Multi-keyword search
- Filter rules
- Log level detection
- Language detection
- Spam filtering

**Examples:**
```
Text: "ERROR: Connection timeout"
Patterns: ["ERROR", "WARNING", "INFO"]
Case Sensitive: False
→ found=True, matched_pattern="ERROR"
```

**Tips:**
- Patterns are checked in order
- Use case-insensitive mode for robust matching
- Returns empty string if no match found

---

### 8. Pattern Replace
**Category:** Pattern Matching  
**Inputs:** Text, Patterns (Array), Replacements (Array)  
**Outputs:** result (String), count (Int)

Replaces multiple patterns in text with corresponding replacements.

**Example Use Cases:**
- Text sanitization
- Batch find-and-replace
- Template substitution
- Data normalization
- Censorship/redaction

**Examples:**
```
Text: "I like cats and dogs"
Patterns: ["cats", "dogs"]
Replacements: ["dogs", "cats"]
→ result="I like dogs and cats", count=2

Text: "TODO: item1. TODO: item2."
Patterns: ["TODO:"]
Replacements: ["DONE:"]
→ result="DONE: item1. DONE: item2.", count=2
```

**Tips:**
- If fewer replacements than patterns, missing ones use empty string
- All occurrences of each pattern are replaced
- Patterns are processed in order (order matters if patterns overlap)

---

## Typical Workflows

### Fuzzy Search Pipeline
```
String Input → Fuzzy Match (threshold 0.8) → If True → Display Result
```

### Data Extraction Pipeline
```
Text Input → Template Extract → Dict Get → String To Int → Math Operations
```

### Log Analysis Pipeline
```
Log Line → Contains Pattern (error keywords) → If True → Template Extract → Database Insert
```

### String Similarity Ranking
```
[Multiple Strings] → For Each → Similarity Score → Sort By Score → Top N Results
```

---

## Performance Notes

- **Levenshtein Distance**: O(n*m) time, O(n*m) space. Efficient for strings up to ~1000 chars.
- **Jaro/Jaro-Winkler**: O(n*m) time. Optimized for short strings (names, words).
- **Fuzzy Match**: Uses SequenceMatcher (fast). Good for real-time use.
- **Template Extract**: Compiled regex. Fast for typical use cases.
- **Sequence Pattern**: Recursive matching. Best for sequences <1000 elements.

---

## Code Generation

All pattern matching nodes support code generation for standalone Python scripts:

- **Levenshtein Distance**: Includes full implementation as helper function
- **Similarity Score**: Uses `difflib.SequenceMatcher`
- **Fuzzy Match**: Uses `difflib.SequenceMatcher` with threshold
- **Wildcard Match**: Converts to regex pattern
- **Template Extract**: Builds regex from template
- **Sequence Pattern**: Simplified implementation (may not handle all edge cases)
- **Contains Pattern**: Simple `in` operator with case handling
- **Pattern Replace**: Uses string `.replace()` method

---

## Testing

All nodes have comprehensive test coverage. Run tests with:

```bash
python -m pytest tests/test_pattern_matching_nodes.py -v
```

43 tests covering:
- Basic functionality
- Edge cases (empty strings, no matches, errors)
- Different algorithms/methods
- Code generation
- Helper functions

---

## Related Nodes

**Complement these nodes with:**
- **Regex nodes**: For more complex pattern matching with regular expressions
- **String nodes**: For basic string operations (concat, split, replace)
- **Validation nodes**: For type checking and data validation
- **Conversion nodes**: To convert extracted string data to other types

---

## Future Enhancements

Potential additions:
- **Phonetic matching** (Soundex, Metaphone)
- **Language detection** using character n-grams
- **Named entity recognition** patterns
- **Fuzzy date/time parsing**
- **Semantic similarity** using word embeddings

---

## Implementation Details

### Levenshtein Distance Algorithm
Uses dynamic programming with space optimization. The algorithm builds a matrix where cell (i,j) represents the distance between the first i characters of string 1 and first j characters of string 2.

### Jaro Similarity
Counts matching characters within a certain distance window, then calculates similarity based on matches and transpositions.

### Jaro-Winkler Enhancement
Adds a bonus for common prefixes (up to 4 characters), making it particularly effective for name matching.

### Template Extraction
Converts `{placeholder}` syntax to regex named groups `(?P<name>[^delimiter]+)`, intelligently detecting delimiters from the template.

---

## Examples in ViPr

Create these node graphs to explore pattern matching:

### Example 1: Spell Checker
```
String Input (user input)
  ↓
Fuzzy Match (pattern="correct", threshold=0.8)
  ↓
If (matches)
  ↓ True
Display "Accepted"
  ↓ False
Display "Did you mean: correct?"
```

### Example 2: Log Parser
```
File Input (log.txt)
  ↓
Split (by newline)
  ↓
For Each Line
  ↓
Template Extract (pattern="[{level}] {timestamp}: {message}")
  ↓
If (matches)
  ↓
Display/Store extracted data
```

### Example 3: Duplicate Detector
```
Array of Strings
  ↓
For Each Pair
  ↓
Similarity Score (method="jaro_winkler")
  ↓
If (score > 0.9)
  ↓
Flag as potential duplicate
```

---

## Support

For questions, bug reports, or feature requests related to pattern matching nodes, refer to the test file `tests/test_pattern_matching_nodes.py` for usage examples.
