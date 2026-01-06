"""
Tests for Pattern Matching Nodes

Tests advanced pattern matching capabilities including:
- Levenshtein distance calculation
- Similarity scoring with multiple algorithms
- Fuzzy string matching
- Wildcard/glob pattern matching
- Template-based extraction
- Sequence pattern matching
"""

import pytest
from nodes.pattern_matching_nodes import (
    LevenshteinDistanceNode,
    SimilarityScoreNode,
    FuzzyStringMatchNode,
    WildcardMatchNode,
    TemplateExtractNode,
    SequencePatternMatchNode,
    ContainsPatternNode,
    PatternReplaceNode,
    levenshtein_distance,
    jaro_similarity,
    jaro_winkler_similarity
)
from type_system import TypedValue, StringType, IntType, FloatType, BoolType, ArrayType, DictType


def set_test_input(node, input_index, value):
    """Helper to mock a connected input for testing."""
    if not isinstance(value, TypedValue):
        from type_system import infer_type
        value = TypedValue(value, infer_type(value))
    
    class MockNode:
        def __init__(self, val):
            self.values = {"value": val}
    
    mock_source = MockNode(value)
    node.input_sockets[input_index]['connection'] = {
        'source_node': mock_source,
        'source_socket': {'name': 'value'}
    }


class TestLevenshteinDistanceNode:
    """Tests for Levenshtein Distance calculation."""
    
    def test_identical_strings(self):
        """Test distance between identical strings is 0."""
        node = LevenshteinDistanceNode(0, 0)
        set_test_input(node, 0, "hello")
        set_test_input(node, 1, "hello")
        node.compute()
        assert node.values["distance"].value == 0
    
    def test_single_substitution(self):
        """Test distance for single character substitution."""
        node = LevenshteinDistanceNode(0, 0)
        set_test_input(node, 0, "kitten")
        set_test_input(node, 1, "sitten")
        node.compute()
        assert node.values["distance"].value == 1
    
    def test_multiple_operations(self):
        """Test distance for multiple operations."""
        node = LevenshteinDistanceNode(0, 0)
        set_test_input(node, 0, "kitten")
        set_test_input(node, 1, "sitting")
        node.compute()
        assert node.values["distance"].value == 3
    
    def test_empty_strings(self):
        """Test distance with empty strings."""
        node = LevenshteinDistanceNode(0, 0)
        set_test_input(node, 0, "")
        set_test_input(node, 1, "hello")
        node.compute()
        assert node.values["distance"].value == 5
    
    def test_code_generation(self):
        """Test code generation for Levenshtein distance."""
        node = LevenshteinDistanceNode(0, 0)
        code = node.generate_code(0, {})
        assert "levenshtein_distance" in code
        assert "def levenshtein_distance" in code


class TestSimilarityScoreNode:
    """Tests for Similarity Score calculation with multiple algorithms."""
    
    def test_ratio_identical(self):
        """Test ratio similarity for identical strings."""
        node = SimilarityScoreNode(0, 0)
        set_test_input(node, 0, "hello")
        set_test_input(node, 1, "hello")
        set_test_input(node, 2, "ratio")
        node.compute()
        assert node.values["score"].value == 1.0
    
    def test_ratio_similar(self):
        """Test ratio similarity for similar strings."""
        node = SimilarityScoreNode(0, 0)
        set_test_input(node, 0, "hello")
        set_test_input(node, 1, "hallo")
        set_test_input(node, 2, "ratio")
        node.compute()
        score = node.values["score"].value
        assert 0.7 < score < 1.0
    
    def test_jaro_similarity(self):
        """Test Jaro similarity algorithm."""
        node = SimilarityScoreNode(0, 0)
        set_test_input(node, 0, "martha")
        set_test_input(node, 1, "marhta")
        set_test_input(node, 2, "jaro")
        node.compute()
        score = node.values["score"].value
        assert 0.9 < score < 1.0  # High similarity
    
    def test_jaro_winkler_similarity(self):
        """Test Jaro-Winkler similarity (bonus for common prefix)."""
        node = SimilarityScoreNode(0, 0)
        set_test_input(node, 0, "dixon")
        set_test_input(node, 1, "dickson")
        set_test_input(node, 2, "jaro_winkler")
        node.compute()
        score = node.values["score"].value
        assert 0.7 < score < 1.0
    
    def test_levenshtein_normalized(self):
        """Test normalized Levenshtein distance."""
        node = SimilarityScoreNode(0, 0)
        set_test_input(node, 0, "kitten")
        set_test_input(node, 1, "sitting")
        set_test_input(node, 2, "levenshtein_normalized")
        node.compute()
        score = node.values["score"].value
        assert 0.5 < score < 0.7  # 3 edits out of 7 chars
    
    def test_unknown_method(self):
        """Test error handling for unknown similarity method."""
        node = SimilarityScoreNode(0, 0)
        set_test_input(node, 0, "hello")
        set_test_input(node, 1, "world")
        set_test_input(node, 2, "unknown")
        node.compute()
        assert node.values["score"].is_error()


class TestFuzzyStringMatchNode:
    """Tests for Fuzzy String Matching."""
    
    def test_exact_match_high_threshold(self):
        """Test exact match with high threshold."""
        node = FuzzyStringMatchNode(0, 0)
        set_test_input(node, 0, "hello world")
        set_test_input(node, 1, "hello world")
        set_test_input(node, 2, 0.9)
        node.compute()
        assert node.values["matches"].value is True
        assert node.values["score"].value == 1.0
    
    def test_fuzzy_match_medium_threshold(self):
        """Test fuzzy match with medium threshold."""
        node = FuzzyStringMatchNode(0, 0)
        set_test_input(node, 0, "hello world")
        set_test_input(node, 1, "helo world")
        set_test_input(node, 2, 0.8)
        node.compute()
        assert node.values["matches"].value is True
        score = node.values["score"].value
        assert 0.8 <= score < 1.0
    
    def test_no_match_high_threshold(self):
        """Test no match when threshold is too high."""
        node = FuzzyStringMatchNode(0, 0)
        set_test_input(node, 0, "hello")
        set_test_input(node, 1, "world")
        set_test_input(node, 2, 0.9)
        node.compute()
        assert node.values["matches"].value is False
        assert node.values["score"].value < 0.9
    
    def test_case_insensitive(self):
        """Test case-insensitive fuzzy matching."""
        node = FuzzyStringMatchNode(0, 0)
        set_test_input(node, 0, "HELLO")
        set_test_input(node, 1, "hello")
        set_test_input(node, 2, 0.9)
        node.compute()
        assert node.values["matches"].value is True


class TestWildcardMatchNode:
    """Tests for Wildcard/Glob Pattern Matching."""
    
    def test_asterisk_wildcard(self):
        """Test * wildcard matching zero or more characters."""
        node = WildcardMatchNode(0, 0)
        set_test_input(node, 0, "hello.txt")
        set_test_input(node, 1, "*.txt")
        node.compute()
        assert node.values["matches"].value is True
    
    def test_question_wildcard(self):
        """Test ? wildcard matching single character."""
        node = WildcardMatchNode(0, 0)
        set_test_input(node, 0, "file1.log")
        set_test_input(node, 1, "file?.log")
        node.compute()
        assert node.values["matches"].value is True
    
    def test_no_match_wildcard(self):
        """Test pattern that doesn't match."""
        node = WildcardMatchNode(0, 0)
        set_test_input(node, 0, "document.pdf")
        set_test_input(node, 1, "*.txt")
        node.compute()
        assert node.values["matches"].value is False
    
    def test_multiple_wildcards(self):
        """Test pattern with multiple wildcards."""
        node = WildcardMatchNode(0, 0)
        set_test_input(node, 0, "test_file_01.txt")
        set_test_input(node, 1, "test_*_??.txt")
        node.compute()
        assert node.values["matches"].value is True
    
    def test_exact_match_no_wildcards(self):
        """Test exact match without wildcards."""
        node = WildcardMatchNode(0, 0)
        set_test_input(node, 0, "exact.txt")
        set_test_input(node, 1, "exact.txt")
        node.compute()
        assert node.values["matches"].value is True


class TestTemplateExtractNode:
    """Tests for Template-Based Data Extraction."""
    
    def test_simple_extraction(self):
        """Test extracting data from simple template."""
        node = TemplateExtractNode(0, 0)
        set_test_input(node, 0, "Hello Alice, you are 30 years old")
        set_test_input(node, 1, "Hello {name}, you are {age} years old")
        node.compute()
        assert node.values["matches"].value is True
        data = node.values["data"].value
        assert data["name"] == "Alice"
        assert data["age"] == "30"
    
    def test_no_match_template(self):
        """Test template that doesn't match."""
        node = TemplateExtractNode(0, 0)
        set_test_input(node, 0, "Goodbye Bob")
        set_test_input(node, 1, "Hello {name}")
        node.compute()
        assert node.values["matches"].value is False
        assert node.values["data"].value == {}
    
    def test_single_placeholder(self):
        """Test template with single placeholder."""
        node = TemplateExtractNode(0, 0)
        set_test_input(node, 0, "User: admin")
        set_test_input(node, 1, "User: {username}")
        node.compute()
        assert node.values["matches"].value is True
        assert node.values["data"].value["username"] == "admin"
    
    def test_no_placeholders_error(self):
        """Test error when template has no placeholders."""
        node = TemplateExtractNode(0, 0)
        set_test_input(node, 0, "Hello World")
        set_test_input(node, 1, "Hello World")
        node.compute()
        assert node.values["matches"].is_error()
    
    def test_multiple_placeholders(self):
        """Test extraction with multiple placeholders."""
        node = TemplateExtractNode(0, 0)
        set_test_input(node, 0, "File: document.txt, Size: 1024, Type: text")
        set_test_input(node, 1, "File: {filename}, Size: {size}, Type: {type}")
        node.compute()
        assert node.values["matches"].value is True
        data = node.values["data"].value
        assert data["filename"] == "document.txt"
        assert data["size"] == "1024"
        assert data["type"] == "text"


class TestSequencePatternMatchNode:
    """Tests for Sequence Pattern Matching."""
    
    def test_exact_sequence_match(self):
        """Test exact sequence matching."""
        node = SequencePatternMatchNode(0, 0)
        set_test_input(node, 0, [1, 2, 3])
        set_test_input(node, 1, [1, 2, 3])
        node.compute()
        assert node.values["matches"].value is True
    
    def test_wildcard_single_element(self):
        """Test ? wildcard matching single element."""
        node = SequencePatternMatchNode(0, 0)
        set_test_input(node, 0, [1, 2, 3])
        set_test_input(node, 1, [1, "?", 3])
        node.compute()
        assert node.values["matches"].value is True
        groups = node.values["groups"].value
        assert 2 in groups
    
    def test_wildcard_multiple_elements(self):
        """Test * wildcard matching multiple elements."""
        node = SequencePatternMatchNode(0, 0)
        set_test_input(node, 0, [1, 2, 3, 4, 5])
        set_test_input(node, 1, [1, "*", 5])
        node.compute()
        assert node.values["matches"].value is True
        groups = node.values["groups"].value
        assert [2, 3, 4] in groups
    
    def test_no_match_sequence(self):
        """Test sequence that doesn't match pattern."""
        node = SequencePatternMatchNode(0, 0)
        set_test_input(node, 0, [1, 2, 3])
        set_test_input(node, 1, [1, 5, 3])
        node.compute()
        assert node.values["matches"].value is False
    
    def test_string_sequence(self):
        """Test pattern matching on string sequences."""
        node = SequencePatternMatchNode(0, 0)
        set_test_input(node, 0, "hello")
        set_test_input(node, 1, "h*o")
        node.compute()
        assert node.values["matches"].value is True


class TestContainsPatternNode:
    """Tests for Contains Pattern checking."""
    
    def test_single_pattern_match(self):
        """Test finding single pattern in text."""
        node = ContainsPatternNode(0, 0)
        set_test_input(node, 0, "hello world")
        set_test_input(node, 1, ["world"])
        set_test_input(node, 2, True)
        node.compute()
        assert node.values["found"].value is True
        assert node.values["matched_pattern"].value == "world"
    
    def test_multiple_patterns_first_match(self):
        """Test finding first matching pattern."""
        node = ContainsPatternNode(0, 0)
        set_test_input(node, 0, "hello world")
        set_test_input(node, 1, ["foo", "world", "bar"])
        set_test_input(node, 2, True)
        node.compute()
        assert node.values["found"].value is True
        assert node.values["matched_pattern"].value == "world"
    
    def test_no_pattern_match(self):
        """Test when no pattern matches."""
        node = ContainsPatternNode(0, 0)
        set_test_input(node, 0, "hello world")
        set_test_input(node, 1, ["foo", "bar"])
        set_test_input(node, 2, True)
        node.compute()
        assert node.values["found"].value is False
        assert node.values["matched_pattern"].value == ""
    
    def test_case_insensitive(self):
        """Test case-insensitive pattern matching."""
        node = ContainsPatternNode(0, 0)
        set_test_input(node, 0, "HELLO WORLD")
        set_test_input(node, 1, ["world"])
        set_test_input(node, 2, False)
        node.compute()
        assert node.values["found"].value is True
    
    def test_case_sensitive(self):
        """Test case-sensitive pattern matching."""
        node = ContainsPatternNode(0, 0)
        set_test_input(node, 0, "HELLO WORLD")
        set_test_input(node, 1, ["world"])
        set_test_input(node, 2, True)
        node.compute()
        assert node.values["found"].value is False


class TestPatternReplaceNode:
    """Tests for Pattern Replace operations."""
    
    def test_single_pattern_replace(self):
        """Test replacing single pattern."""
        node = PatternReplaceNode(0, 0)
        set_test_input(node, 0, "hello world")
        set_test_input(node, 1, ["world"])
        set_test_input(node, 2, ["universe"])
        node.compute()
        assert node.values["result"].value == "hello universe"
        assert node.values["count"].value == 1
    
    def test_multiple_pattern_replace(self):
        """Test replacing multiple patterns."""
        node = PatternReplaceNode(0, 0)
        set_test_input(node, 0, "foo bar baz")
        set_test_input(node, 1, ["foo", "baz"])
        set_test_input(node, 2, ["FOO", "BAZ"])
        node.compute()
        assert node.values["result"].value == "FOO bar BAZ"
        assert node.values["count"].value == 2
    
    def test_multiple_occurrences(self):
        """Test replacing multiple occurrences of same pattern."""
        node = PatternReplaceNode(0, 0)
        set_test_input(node, 0, "foo foo foo")
        set_test_input(node, 1, ["foo"])
        set_test_input(node, 2, ["bar"])
        node.compute()
        assert node.values["result"].value == "bar bar bar"
        assert node.values["count"].value == 3
    
    def test_no_replacement(self):
        """Test when pattern not found."""
        node = PatternReplaceNode(0, 0)
        set_test_input(node, 0, "hello world")
        set_test_input(node, 1, ["foo"])
        set_test_input(node, 2, ["bar"])
        node.compute()
        assert node.values["result"].value == "hello world"
        assert node.values["count"].value == 0
    
    def test_empty_replacement(self):
        """Test replacing with empty string (deletion)."""
        node = PatternReplaceNode(0, 0)
        set_test_input(node, 0, "hello world")
        set_test_input(node, 1, ["hello "])
        set_test_input(node, 2, [""])
        node.compute()
        assert node.values["result"].value == "world"


class TestHelperFunctions:
    """Tests for helper functions used by nodes."""
    
    def test_levenshtein_distance_function(self):
        """Test standalone Levenshtein distance function."""
        assert levenshtein_distance("", "") == 0
        assert levenshtein_distance("a", "") == 1
        assert levenshtein_distance("", "a") == 1
        assert levenshtein_distance("kitten", "sitting") == 3
        assert levenshtein_distance("saturday", "sunday") == 3
    
    def test_jaro_similarity_function(self):
        """Test standalone Jaro similarity function."""
        assert jaro_similarity("", "") == 1.0
        assert jaro_similarity("abc", "abc") == 1.0
        assert 0.9 < jaro_similarity("martha", "marhta") < 1.0
        assert jaro_similarity("abc", "xyz") == 0.0
    
    def test_jaro_winkler_similarity_function(self):
        """Test standalone Jaro-Winkler similarity function."""
        assert jaro_winkler_similarity("", "") == 1.0
        assert jaro_winkler_similarity("abc", "abc") == 1.0
        # Jaro-Winkler gives bonus for common prefix
        jw = jaro_winkler_similarity("dixon", "dickson")
        j = jaro_similarity("dixon", "dickson")
        assert jw > j  # Jaro-Winkler should be higher due to common prefix


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
