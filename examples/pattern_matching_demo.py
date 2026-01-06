"""
Pattern Matching Nodes Demo

Demonstrates the advanced pattern matching capabilities in ViPr:
1. Levenshtein Distance - Calculate edit distance between strings
2. Similarity Score - Multiple algorithms (ratio, Jaro, Jaro-Winkler, Levenshtein)
3. Fuzzy Match - Pattern matching with tolerance for errors
4. Wildcard Match - Glob-style pattern matching with * and ?
5. Template Extract - Extract structured data from text
6. Sequence Pattern - Match sequences with wildcards
7. Contains Pattern - Check if text contains any of multiple patterns
8. Pattern Replace - Replace multiple patterns in text
"""

from nodes.pattern_matching_nodes import (
    LevenshteinDistanceNode,
    SimilarityScoreNode,
    FuzzyStringMatchNode,
    WildcardMatchNode,
    TemplateExtractNode,
    SequencePatternMatchNode,
    ContainsPatternNode,
    PatternReplaceNode
)
from nodes.input_nodes import StringNode
from nodes.output_nodes import DisplayNode
from type_system import TypedValue, StringType, FloatType, IntType, ArrayType


def demo_levenshtein_distance():
    """Demo 1: Calculate edit distance between strings."""
    print("\n=== Demo 1: Levenshtein Distance ===")
    
    # Create nodes
    str1 = StringNode(0, 0, value="kitten")
    str2 = StringNode(0, 0, value="sitting")
    distance_node = LevenshteinDistanceNode(0, 0)
    
    # Connect and compute
    str1.compute()
    str2.compute()
    
    distance_node.input_sockets[0]['connection'] = {
        'source_node': str1,
        'source_socket': {'name': 'value'}
    }
    distance_node.input_sockets[1]['connection'] = {
        'source_node': str2,
        'source_socket': {'name': 'value'}
    }
    
    distance_node.compute()
    
    print(f"String 1: {str1.value}")
    print(f"String 2: {str2.value}")
    print(f"Edit Distance: {distance_node.values['distance'].value}")
    print("(3 operations: k→s, e→i, insert 'g')")


def demo_similarity_scores():
    """Demo 2: Compare strings with multiple similarity algorithms."""
    print("\n=== Demo 2: Similarity Scores ===")
    
    test_pairs = [
        ("hello", "hallo", "Similar words"),
        ("martha", "marhta", "Transposed letters"),
        ("dixon", "dickson", "Common prefix"),
    ]
    
    methods = ["ratio", "jaro", "jaro_winkler", "levenshtein_normalized"]
    
    for s1, s2, description in test_pairs:
        print(f"\n{description}: '{s1}' vs '{s2}'")
        
        for method in methods:
            str1 = StringNode(0, 0, value=s1)
            str2 = StringNode(0, 0, value=s2)
            method_node = StringNode(0, 0, value=method)
            sim_node = SimilarityScoreNode(0, 0)
            
            str1.compute()
            str2.compute()
            method_node.compute()
            
            sim_node.input_sockets[0]['connection'] = {
                'source_node': str1,
                'source_socket': {'name': 'value'}
            }
            sim_node.input_sockets[1]['connection'] = {
                'source_node': str2,
                'source_socket': {'name': 'value'}
            }
            sim_node.input_sockets[2]['connection'] = {
                'source_node': method_node,
                'source_socket': {'name': 'value'}
            }
            
            sim_node.compute()
            score = sim_node.values['score'].value
            print(f"  {method:25s}: {score:.4f}")


def demo_fuzzy_matching():
    """Demo 3: Fuzzy string matching with threshold."""
    print("\n=== Demo 3: Fuzzy String Matching ===")
    
    searches = [
        ("hello world", "helo world", 0.8, "Typo tolerance"),
        ("algorithm", "algoritm", 0.85, "Missing letter"),
        ("python", "java", 0.5, "Different words"),
    ]
    
    for text, pattern, threshold, description in searches:
        str_node = StringNode(0, 0, value=text)
        pattern_node = StringNode(0, 0, value=pattern)
        threshold_node = StringNode(0, 0, value=str(threshold))
        fuzzy_node = FuzzyStringMatchNode(0, 0)
        
        str_node.compute()
        pattern_node.compute()
        threshold_node.compute()
        
        fuzzy_node.input_sockets[0]['connection'] = {
            'source_node': str_node,
            'source_socket': {'name': 'value'}
        }
        fuzzy_node.input_sockets[1]['connection'] = {
            'source_node': pattern_node,
            'source_socket': {'name': 'value'}
        }
        threshold_node.values['value'] = TypedValue(threshold, FloatType())
        fuzzy_node.input_sockets[2]['connection'] = {
            'source_node': threshold_node,
            'source_socket': {'name': 'value'}
        }
        
        fuzzy_node.compute()
        matches = fuzzy_node.values['matches'].value
        score = fuzzy_node.values['score'].value
        
        print(f"{description}:")
        print(f"  Text: '{text}' vs Pattern: '{pattern}'")
        print(f"  Threshold: {threshold}, Score: {score:.4f}, Matches: {matches}")


def demo_wildcard_matching():
    """Demo 4: Glob-style wildcard pattern matching."""
    print("\n=== Demo 4: Wildcard Pattern Matching ===")
    
    patterns = [
        ("document.txt", "*.txt", "Extension matching"),
        ("file123.log", "file???.log", "Fixed-length wildcard"),
        ("test_module_v2.py", "test_*_v?.py", "Multiple wildcards"),
        ("image.png", "*.jpg", "Non-matching extension"),
    ]
    
    for text, pattern, description in patterns:
        str_node = StringNode(0, 0, value=text)
        pattern_node = StringNode(0, 0, value=pattern)
        wildcard_node = WildcardMatchNode(0, 0)
        
        str_node.compute()
        pattern_node.compute()
        
        wildcard_node.input_sockets[0]['connection'] = {
            'source_node': str_node,
            'source_socket': {'name': 'value'}
        }
        wildcard_node.input_sockets[1]['connection'] = {
            'source_node': pattern_node,
            'source_socket': {'name': 'value'}
        }
        
        wildcard_node.compute()
        matches = wildcard_node.values['matches'].value
        
        print(f"{description}:")
        print(f"  '{text}' matches '{pattern}': {matches}")


def demo_template_extraction():
    """Demo 5: Extract structured data using templates."""
    print("\n=== Demo 5: Template-Based Data Extraction ===")
    
    examples = [
        (
            "User: alice, Age: 25, Status: active",
            "User: {username}, Age: {age}, Status: {status}",
            "User profile extraction"
        ),
        (
            "Error at line 42 in file main.py",
            "Error at line {line} in file {filename}",
            "Log parsing"
        ),
        (
            "Temperature: 23.5°C, Humidity: 65%, Pressure: 1013 hPa",
            "Temperature: {temp}°C, Humidity: {humidity}%, Pressure: {pressure} hPa",
            "Sensor data parsing"
        ),
    ]
    
    for text, template, description in examples:
        text_node = StringNode(0, 0, value=text)
        template_node = StringNode(0, 0, value=template)
        extract_node = TemplateExtractNode(0, 0)
        
        text_node.compute()
        template_node.compute()
        
        extract_node.input_sockets[0]['connection'] = {
            'source_node': text_node,
            'source_socket': {'name': 'value'}
        }
        extract_node.input_sockets[1]['connection'] = {
            'source_node': template_node,
            'source_socket': {'name': 'value'}
        }
        
        extract_node.compute()
        matches = extract_node.values['matches'].value
        data = extract_node.values['data'].value
        
        print(f"\n{description}:")
        print(f"  Text: {text}")
        print(f"  Template: {template}")
        print(f"  Matches: {matches}")
        if matches:
            print(f"  Extracted data:")
            for key, value in data.items():
                print(f"    {key}: {value}")


def demo_sequence_patterns():
    """Demo 6: Match sequences with wildcards."""
    print("\n=== Demo 6: Sequence Pattern Matching ===")
    
    examples = [
        ([1, 2, 3, 4, 5], [1, "*", 5], "Match numbers with wildcard"),
        (["a", "b", "c"], ["a", "?", "c"], "Single element wildcard"),
        ("hello", "h*o", "String as sequence"),
    ]
    
    for sequence, pattern, description in examples:
        from nodes.input_nodes import ArrayNode
        
        seq_node = ArrayNode(0, 0, value=str(sequence))
        pat_node = ArrayNode(0, 0, value=str(pattern))
        match_node = SequencePatternMatchNode(0, 0)
        
        seq_node.values['value'] = TypedValue(sequence, ArrayType())
        pat_node.values['value'] = TypedValue(pattern, ArrayType())
        
        match_node.input_sockets[0]['connection'] = {
            'source_node': seq_node,
            'source_socket': {'name': 'value'}
        }
        match_node.input_sockets[1]['connection'] = {
            'source_node': pat_node,
            'source_socket': {'name': 'value'}
        }
        
        match_node.compute()
        matches = match_node.values['matches'].value
        groups = match_node.values['groups'].value
        
        print(f"{description}:")
        print(f"  Sequence: {sequence}")
        print(f"  Pattern: {pattern}")
        print(f"  Matches: {matches}")
        if matches and groups:
            print(f"  Captured groups: {groups}")


def demo_contains_pattern():
    """Demo 7: Check if text contains any of multiple patterns."""
    print("\n=== Demo 7: Contains Pattern ===")
    
    examples = [
        ("The quick brown fox", ["fox", "dog", "cat"], True, "Find animal"),
        ("ERROR: Connection timeout", ["ERROR", "WARNING", "INFO"], False, "Log level (case-insensitive)"),
        ("python programming", ["java", "c++", "rust"], True, "Language check"),
    ]
    
    for text, patterns, case_sensitive, description in examples:
        from nodes.input_nodes import ArrayNode, BoolNode
        
        text_node = StringNode(0, 0, value=text)
        pattern_node = ArrayNode(0, 0, value=str(patterns))
        case_node = BoolNode(0, 0, value=case_sensitive)
        
        text_node.compute()
        pattern_node.values['value'] = TypedValue(patterns, ArrayType())
        case_node.compute()
        
        contains_node = ContainsPatternNode(0, 0)
        
        contains_node.input_sockets[0]['connection'] = {
            'source_node': text_node,
            'source_socket': {'name': 'value'}
        }
        contains_node.input_sockets[1]['connection'] = {
            'source_node': pattern_node,
            'source_socket': {'name': 'value'}
        }
        contains_node.input_sockets[2]['connection'] = {
            'source_node': case_node,
            'source_socket': {'name': 'value'}
        }
        
        contains_node.compute()
        found = contains_node.values['found'].value
        matched = contains_node.values['matched_pattern'].value
        
        print(f"{description}:")
        print(f"  Text: '{text}'")
        print(f"  Patterns: {patterns}")
        print(f"  Case-sensitive: {case_sensitive}")
        print(f"  Found: {found}, Matched: '{matched}'")


def demo_pattern_replace():
    """Demo 8: Replace multiple patterns in text."""
    print("\n=== Demo 8: Pattern Replace ===")
    
    examples = [
        (
            "Hello world, goodbye world",
            ["world"],
            ["universe"],
            "Simple replacement"
        ),
        (
            "I like cats and dogs",
            ["cats", "dogs"],
            ["dogs", "cats"],
            "Swap words"
        ),
        (
            "TODO: Fix bug. TODO: Add tests. TODO: Update docs.",
            ["TODO:"],
            ["DONE:"],
            "Update status"
        ),
    ]
    
    for text, patterns, replacements, description in examples:
        from nodes.input_nodes import ArrayNode
        
        text_node = StringNode(0, 0, value=text)
        pattern_node = ArrayNode(0, 0, value=str(patterns))
        replace_node = ArrayNode(0, 0, value=str(replacements))
        
        text_node.compute()
        pattern_node.values['value'] = TypedValue(patterns, ArrayType())
        replace_node.values['value'] = TypedValue(replacements, ArrayType())
        
        replace_pattern_node = PatternReplaceNode(0, 0)
        
        replace_pattern_node.input_sockets[0]['connection'] = {
            'source_node': text_node,
            'source_socket': {'name': 'value'}
        }
        replace_pattern_node.input_sockets[1]['connection'] = {
            'source_node': pattern_node,
            'source_socket': {'name': 'value'}
        }
        replace_pattern_node.input_sockets[2]['connection'] = {
            'source_node': replace_node,
            'source_socket': {'name': 'value'}
        }
        
        replace_pattern_node.compute()
        result = replace_pattern_node.values['result'].value
        count = replace_pattern_node.values['count'].value
        
        print(f"\n{description}:")
        print(f"  Original: {text}")
        print(f"  Patterns: {patterns} → {replacements}")
        print(f"  Result: {result}")
        print(f"  Replacements made: {count}")


def main():
    """Run all pattern matching demos."""
    print("=" * 70)
    print("VIPR PATTERN MATCHING NODES - COMPREHENSIVE DEMO")
    print("=" * 70)
    
    demo_levenshtein_distance()
    demo_similarity_scores()
    demo_fuzzy_matching()
    demo_wildcard_matching()
    demo_template_extraction()
    demo_sequence_patterns()
    demo_contains_pattern()
    demo_pattern_replace()
    
    print("\n" + "=" * 70)
    print("DEMO COMPLETE")
    print("=" * 70)
    print("\nAll 8 pattern matching node types demonstrated!")
    print("These nodes enable powerful text and sequence analysis in ViPr.")


if __name__ == "__main__":
    main()
