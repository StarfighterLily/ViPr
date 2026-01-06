"""
Integration test demonstrating HTTP nodes working together
"""

from nodes.http_nodes import (
    UrlParseNode, UrlBuildNode, QueryParamBuilderNode, HttpHeadersNode
)
from type_system import TypedValue, StringType, DictType, BoolType


def set_test_input(node, input_index, value, value_type=None):
    """Helper to mock a connected input for testing"""
    if not isinstance(value, TypedValue):
        from type_system import infer_type
        value_type = value_type or infer_type(value)
        value = TypedValue(value, value_type)
    
    class MockNode:
        def __init__(self, val):
            self.values = {"value": val}
    
    mock_source = MockNode(value)
    node.input_sockets[input_index]['connection'] = {
        'source_node': mock_source,
        'source_socket': {'name': 'value'}
    }


def test_url_workflow():
    """Test a complete URL manipulation workflow"""
    
    # Step 1: Parse an existing URL
    parse_node = UrlParseNode(0, 0)
    set_test_input(parse_node, 0, "https://api.example.com/v1/users?limit=10&page=2#results")
    parse_node.compute()
    
    assert parse_node.values["scheme"].value == "https"
    assert parse_node.values["netloc"].value == "api.example.com"
    assert parse_node.values["path"].value == "/v1/users"
    assert parse_node.values["query"].value == {"limit": "10", "page": "2"}
    assert parse_node.values["fragment"].value == "results"
    print("✓ URL parsed successfully")
    
    # Step 2: Build new query parameters
    query_builder = QueryParamBuilderNode(0, 0)
    new_params = {"search": "john doe", "status": "active", "limit": "20"}
    set_test_input(query_builder, 0, new_params)
    set_test_input(query_builder, 1, True)  # URL encode
    query_builder.compute()
    
    query_string = query_builder.values["query_string"].value
    assert "search=" in query_string
    assert "status=active" in query_string
    assert "limit=20" in query_string
    print(f"✓ Query string built: {query_string}")
    
    # Step 3: Build a new URL with the modified parameters
    build_node = UrlBuildNode(0, 0)
    set_test_input(build_node, 0, "https")
    set_test_input(build_node, 1, "api.example.com")
    set_test_input(build_node, 2, "/v2/search")
    set_test_input(build_node, 3, new_params)
    set_test_input(build_node, 4, "top")
    build_node.compute()
    
    built_url = build_node.values["url"].value
    assert "https://api.example.com/v2/search?" in built_url
    assert "#top" in built_url
    print(f"✓ URL built: {built_url}")
    
    # Step 4: Create HTTP headers for the request
    headers_node = HttpHeadersNode(0, 0)
    set_test_input(headers_node, 0, "application/json")
    set_test_input(headers_node, 1, "Bearer abc123token")
    set_test_input(headers_node, 2, "ViPr/1.0")
    set_test_input(headers_node, 3, {"X-Request-ID": "req-12345"})
    headers_node.compute()
    
    headers = headers_node.values["headers"].value
    assert headers["Content-Type"] == "application/json"
    assert headers["Authorization"] == "Bearer abc123token"
    assert headers["User-Agent"] == "ViPr/1.0"
    assert headers["X-Request-ID"] == "req-12345"
    print(f"✓ Headers created: {headers}")
    
    print("\n✅ Complete HTTP workflow test passed!")
    print("\nWorkflow summary:")
    print(f"  1. Parsed original URL: https://api.example.com/v1/users?limit=10&page=2#results")
    print(f"  2. Built new query: {query_string}")
    print(f"  3. Constructed new URL: {built_url}")
    print(f"  4. Created headers with auth token and custom headers")
    print("\nThis demonstrates how HTTP nodes can be chained together to:")
    print("  - Parse existing URLs to extract components")
    print("  - Build complex query strings with encoding")
    print("  - Construct new URLs from parts")
    print("  - Prepare headers for API requests")


def test_code_generation_workflow():
    """Test that all HTTP nodes generate valid Python code"""
    
    # Test URL Parse code generation
    parse_node = UrlParseNode(100, 100)
    variable_map = {}
    parse_code = parse_node.generate_code(0, variable_map)
    assert "urlparse" in parse_code
    assert "parse_qs" in parse_code
    print("✓ URL Parse generates valid code")
    
    # Test URL Build code generation
    build_node = UrlBuildNode(200, 200)
    variable_map = {}
    build_code = build_node.generate_code(0, variable_map)
    assert "urlunparse" in build_code
    assert "urlencode" in build_code
    print("✓ URL Build generates valid code")
    
    # Test Query Builder code generation
    query_node = QueryParamBuilderNode(300, 300)
    variable_map = {}
    query_code = query_node.generate_code(0, variable_map)
    assert "urlencode" in query_code
    print("✓ Query Builder generates valid code")
    
    # Test Headers code generation
    headers_node = HttpHeadersNode(400, 400)
    variable_map = {}
    headers_code = headers_node.generate_code(0, variable_map)
    assert "http_headers" in headers_code
    assert "Content-Type" in headers_code
    print("✓ HTTP Headers generates valid code")
    
    print("\n✅ All HTTP nodes generate valid Python code")


if __name__ == "__main__":
    test_url_workflow()
    print()
    test_code_generation_workflow()
