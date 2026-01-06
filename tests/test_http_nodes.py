"""
Tests for HTTP & Web operations nodes
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from nodes.http_nodes import (
    HttpGetNode, HttpPostNode, UrlParseNode, UrlBuildNode,
    QueryParamBuilderNode, HttpHeadersNode, REQUESTS_AVAILABLE
)
from type_system import TypedValue, StringType, IntType, DictType, BoolType, ErrorType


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


class TestUrlParseNode:
    """Test URL parsing functionality"""
    
    def test_parse_simple_url(self):
        node = UrlParseNode(0, 0)
        set_test_input(node, 0, "https://example.com/path")
        node.compute()
        
        assert node.values["scheme"].value == "https"
        assert node.values["netloc"].value == "example.com"
        assert node.values["path"].value == "/path"
        assert node.values["query"].value == {}
        assert node.values["fragment"].value == ""
        assert node.values["valid"].value == True
    
    def test_parse_url_with_query(self):
        node = UrlParseNode(0, 0)
        set_test_input(node, 0, "https://api.example.com/search?q=test&limit=10")
        node.compute()
        
        assert node.values["scheme"].value == "https"
        assert node.values["netloc"].value == "api.example.com"
        assert node.values["path"].value == "/search"
        assert node.values["query"].value == {"q": "test", "limit": "10"}
        assert node.values["valid"].value == True
    
    def test_parse_url_with_fragment(self):
        node = UrlParseNode(0, 0)
        set_test_input(node, 0, "https://example.com/page#section")
        node.compute()
        
        assert node.values["scheme"].value == "https"
        assert node.values["netloc"].value == "example.com"
        assert node.values["path"].value == "/page"
        assert node.values["fragment"].value == "section"
        assert node.values["valid"].value == True
    
    def test_parse_empty_url(self):
        node = UrlParseNode(0, 0)
        set_test_input(node, 0, "")
        node.compute()
        
        assert node.values["scheme"].value == ""
        assert node.values["netloc"].value == ""
        assert node.values["valid"].value == False
    
    def test_parse_url_with_port(self):
        node = UrlParseNode(0, 0)
        set_test_input(node, 0, "http://localhost:8080/api/v1")
        node.compute()
        
        assert node.values["scheme"].value == "http"
        assert node.values["netloc"].value == "localhost:8080"
        assert node.values["path"].value == "/api/v1"
        assert node.values["valid"].value == True
    
    def test_code_generation(self):
        node = UrlParseNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "from urllib.parse import urlparse, parse_qs" in code
        assert "parsed_url = urlparse(" in code
        assert "parsed_url_scheme" in code
        assert "parsed_url_query" in code


class TestUrlBuildNode:
    """Test URL building functionality"""
    
    def test_build_simple_url(self):
        node = UrlBuildNode(0, 0)
        set_test_input(node, 0, "https")
        set_test_input(node, 1, "example.com")
        set_test_input(node, 2, "/path")
        node.compute()
        
        assert node.values["url"].value == "https://example.com/path"
    
    def test_build_url_with_query_dict(self):
        node = UrlBuildNode(0, 0)
        set_test_input(node, 0, "https")
        set_test_input(node, 1, "example.com")
        set_test_input(node, 2, "/search")
        set_test_input(node, 3, {"q": "test", "limit": "10"})
        node.compute()
        
        # URL encoding may vary order
        url = node.values["url"].value
        assert url.startswith("https://example.com/search?")
        assert "q=test" in url
        assert "limit=10" in url
    
    def test_build_url_with_fragment(self):
        node = UrlBuildNode(0, 0)
        set_test_input(node, 0, "https")
        set_test_input(node, 1, "example.com")
        set_test_input(node, 2, "/page")
        set_test_input(node, 3, {})
        set_test_input(node, 4, "section")
        node.compute()
        
        assert node.values["url"].value == "https://example.com/page#section"
    
    def test_build_url_defaults(self):
        node = UrlBuildNode(0, 0)
        # Only set netloc, use defaults for others
        set_test_input(node, 1, "example.com")
        node.compute()
        
        assert "example.com" in node.values["url"].value
    
    def test_code_generation(self):
        node = UrlBuildNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "from urllib.parse import urlunparse, urlencode" in code
        assert "built_url" in code
        assert "urlunparse" in code


class TestQueryParamBuilderNode:
    """Test query parameter building"""
    
    def test_build_query_string(self):
        node = QueryParamBuilderNode(0, 0)
        set_test_input(node, 0, {"q": "test search", "limit": "10", "offset": "0"})
        node.compute()
        
        query = node.values["query_string"].value
        assert "q=test" in query
        assert "limit=10" in query
        assert "offset=0" in query
        assert node.values["param_dict"].value == {"q": "test search", "limit": "10", "offset": "0"}
    
    def test_build_empty_query(self):
        node = QueryParamBuilderNode(0, 0)
        set_test_input(node, 0, {})
        node.compute()
        
        assert node.values["query_string"].value == ""
        assert node.values["param_dict"].value == {}
    
    def test_url_encoding(self):
        node = QueryParamBuilderNode(0, 0)
        set_test_input(node, 0, {"search": "hello world", "tag": "python&java"})
        set_test_input(node, 1, True)  # encode=True
        node.compute()
        
        query = node.values["query_string"].value
        # URL encoding should encode spaces and special chars
        assert "hello" in query
        assert "world" in query or "+" in query  # Space encoded
    
    def test_no_encoding(self):
        node = QueryParamBuilderNode(0, 0)
        set_test_input(node, 0, {"a": "1", "b": "2"})
        set_test_input(node, 1, False)  # encode=False
        node.compute()
        
        query = node.values["query_string"].value
        # Should be simple key=value pairs
        assert "a=1" in query
        assert "b=2" in query
    
    def test_invalid_input_type(self):
        node = QueryParamBuilderNode(0, 0)
        set_test_input(node, 0, "not a dict")
        node.compute()
        
        assert node.values["query_string"].is_error()
    
    def test_code_generation(self):
        node = QueryParamBuilderNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "from urllib.parse import urlencode" in code
        assert "query_string" in code


class TestHttpHeadersNode:
    """Test HTTP headers construction"""
    
    def test_build_headers_all_fields(self):
        node = HttpHeadersNode(0, 0)
        set_test_input(node, 0, "application/json")
        set_test_input(node, 1, "Bearer token123")
        set_test_input(node, 2, "Mozilla/5.0")
        set_test_input(node, 3, {"X-Custom": "value"})
        node.compute()
        
        headers = node.values["headers"].value
        assert headers["Content-Type"] == "application/json"
        assert headers["Authorization"] == "Bearer token123"
        assert headers["User-Agent"] == "Mozilla/5.0"
        assert headers["X-Custom"] == "value"
    
    def test_build_headers_partial(self):
        node = HttpHeadersNode(0, 0)
        set_test_input(node, 0, "application/json")
        # Leave others empty
        node.compute()
        
        headers = node.values["headers"].value
        assert headers["Content-Type"] == "application/json"
        assert "Authorization" not in headers
        assert "User-Agent" not in headers
    
    def test_build_headers_custom_only(self):
        node = HttpHeadersNode(0, 0)
        set_test_input(node, 3, {"X-API-Key": "secret", "X-Version": "1.0"})
        node.compute()
        
        headers = node.values["headers"].value
        assert headers["X-API-Key"] == "secret"
        assert headers["X-Version"] == "1.0"
    
    def test_build_headers_empty(self):
        node = HttpHeadersNode(0, 0)
        node.compute()
        
        headers = node.values["headers"].value
        assert headers == {}
    
    def test_code_generation(self):
        node = HttpHeadersNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "http_headers = {}" in code
        assert "Content-Type" in code
        assert "Authorization" in code
        assert "User-Agent" in code


@pytest.mark.skipif(not REQUESTS_AVAILABLE, reason="requests library not available")
class TestHttpGetNode:
    """Test HTTP GET requests (requires requests library)"""
    
    @patch('nodes.http_nodes.requests.get')
    def test_get_request_success_json(self, mock_get):
        # Mock successful JSON response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"result": "success", "data": [1, 2, 3]}
        mock_response.text = '{"result": "success"}'
        mock_get.return_value = mock_response
        
        node = HttpGetNode(0, 0)
        set_test_input(node, 0, "https://api.example.com/data")
        node.compute()
        
        assert node.values["status_code"].value == 200
        assert node.values["success"].value == True
        assert node.values["response"].value == {"result": "success", "data": [1, 2, 3]}
        mock_get.assert_called_once()
    
    @patch('nodes.http_nodes.requests.get')
    def test_get_request_success_text(self, mock_get):
        # Mock successful text response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.side_effect = ValueError("Not JSON")
        mock_response.text = "Plain text response"
        mock_get.return_value = mock_response
        
        node = HttpGetNode(0, 0)
        set_test_input(node, 0, "https://example.com/page")
        node.compute()
        
        assert node.values["status_code"].value == 200
        assert node.values["success"].value == True
        assert node.values["response"].value == "Plain text response"
    
    @patch('nodes.http_nodes.requests.get')
    def test_get_request_with_headers(self, mock_get):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {}
        mock_get.return_value = mock_response
        
        node = HttpGetNode(0, 0)
        set_test_input(node, 0, "https://api.example.com")
        set_test_input(node, 1, {"Authorization": "Bearer token"})
        node.compute()
        
        # Check headers were passed
        call_args = mock_get.call_args
        assert call_args[1]['headers'] == {"Authorization": "Bearer token"}
    
    @patch('nodes.http_nodes.requests.get')
    def test_get_request_with_timeout(self, mock_get):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {}
        mock_get.return_value = mock_response
        
        node = HttpGetNode(0, 0)
        set_test_input(node, 0, "https://api.example.com")
        set_test_input(node, 2, 60)  # Custom timeout
        node.compute()
        
        call_args = mock_get.call_args
        assert call_args[1]['timeout'] == 60
    
    @patch('nodes.http_nodes.requests.get')
    def test_get_request_404(self, mock_get):
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.json.side_effect = ValueError()
        mock_response.text = "Not Found"
        mock_get.return_value = mock_response
        
        node = HttpGetNode(0, 0)
        set_test_input(node, 0, "https://example.com/notfound")
        node.compute()
        
        assert node.values["status_code"].value == 404
        assert node.values["success"].value == False
    
    @patch('nodes.http_nodes.requests.get')
    def test_get_request_timeout(self, mock_get):
        import requests
        mock_get.side_effect = requests.exceptions.Timeout("Timed out")
        
        node = HttpGetNode(0, 0)
        set_test_input(node, 0, "https://example.com")
        node.compute()
        
        assert node.values["status_code"].value == 0
        assert node.values["success"].value == False
        assert node.values["response"].is_error()
    
    @patch('nodes.http_nodes.requests.get')
    def test_get_request_connection_error(self, mock_get):
        import requests
        mock_get.side_effect = requests.exceptions.ConnectionError("Failed to connect")
        
        node = HttpGetNode(0, 0)
        set_test_input(node, 0, "https://invalid.example.com")
        node.compute()
        
        assert node.values["status_code"].value == 0
        assert node.values["success"].value == False
        assert node.values["response"].is_error()
    
    def test_get_request_no_url(self):
        node = HttpGetNode(0, 0)
        set_test_input(node, 0, "")
        node.compute()
        
        assert node.values["status_code"].value == 0
        assert node.values["success"].value == False
        assert node.values["response"].is_error()
    
    def test_code_generation(self):
        node = HttpGetNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "import requests" in code
        assert "requests.get" in code
        assert "status_code" in code
        assert "json()" in code


@pytest.mark.skipif(not REQUESTS_AVAILABLE, reason="requests library not available")
class TestHttpPostNode:
    """Test HTTP POST requests (requires requests library)"""
    
    @patch('nodes.http_nodes.requests.post')
    def test_post_request_json_data(self, mock_post):
        mock_response = Mock()
        mock_response.status_code = 201
        mock_response.json.return_value = {"id": 123, "status": "created"}
        mock_post.return_value = mock_response
        
        node = HttpPostNode(0, 0)
        set_test_input(node, 0, "https://api.example.com/items")
        set_test_input(node, 1, {"name": "Test Item", "value": 42})
        node.compute()
        
        assert node.values["status_code"].value == 201
        assert node.values["success"].value == True
        assert node.values["response"].value == {"id": 123, "status": "created"}
        
        # Check JSON was sent
        call_args = mock_post.call_args
        assert 'json' in call_args[1]
    
    @patch('nodes.http_nodes.requests.post')
    def test_post_request_string_data(self, mock_post):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.side_effect = ValueError()
        mock_response.text = "OK"
        mock_post.return_value = mock_response
        
        node = HttpPostNode(0, 0)
        set_test_input(node, 0, "https://api.example.com/webhook")
        set_test_input(node, 1, "plain text payload")
        node.compute()
        
        assert node.values["status_code"].value == 200
        assert node.values["success"].value == True
        
        # Check data was sent (not json)
        call_args = mock_post.call_args
        assert 'data' in call_args[1]
    
    @patch('nodes.http_nodes.requests.post')
    def test_post_request_with_headers(self, mock_post):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {}
        mock_post.return_value = mock_response
        
        node = HttpPostNode(0, 0)
        set_test_input(node, 0, "https://api.example.com")
        set_test_input(node, 1, {"data": "value"})
        set_test_input(node, 2, {"X-API-Key": "secret"})
        node.compute()
        
        call_args = mock_post.call_args
        assert call_args[1]['headers'] == {"X-API-Key": "secret"}
    
    @patch('nodes.http_nodes.requests.post')
    def test_post_request_error(self, mock_post):
        import requests
        mock_post.side_effect = requests.exceptions.RequestException("Error")
        
        node = HttpPostNode(0, 0)
        set_test_input(node, 0, "https://api.example.com")
        set_test_input(node, 1, {})
        node.compute()
        
        assert node.values["status_code"].value == 0
        assert node.values["success"].value == False
        assert node.values["response"].is_error()
    
    def test_code_generation(self):
        node = HttpPostNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "import requests" in code
        assert "requests.post" in code
        assert "isinstance" in code  # Check for dict vs string
        assert "json=" in code
        assert "data=" in code


# =============================================================================
# HTML Parsing Node Tests
# =============================================================================

try:
    from nodes.http_nodes import (
        HtmlParseNode, HtmlSelectNode, HtmlTextNode, HtmlAttributeNode,
        HtmlLinksNode, HtmlImagesNode, HtmlTableNode, BS4_AVAILABLE
    )
except ImportError:
    BS4_AVAILABLE = False


@pytest.mark.skipif(not BS4_AVAILABLE, reason="beautifulsoup4 not installed")
class TestHtmlParseNode:
    """Test HTML parsing functionality"""
    
    SAMPLE_HTML = """
    <!DOCTYPE html>
    <html>
    <head><title>Test Page</title></head>
    <body>
        <div id="main" class="container">
            <h1>Hello World</h1>
            <p class="intro">This is a test.</p>
            <a href="/link1">Link 1</a>
            <a href="https://example.com">Link 2</a>
        </div>
    </body>
    </html>
    """
    
    def test_parse_valid_html(self):
        node = HtmlParseNode(0, 0)
        set_test_input(node, 0, self.SAMPLE_HTML)
        node.compute()
        
        assert node.values["success"].value == True
        assert "Hello World" in node.values["document"].value
    
    def test_parse_empty_html(self):
        node = HtmlParseNode(0, 0)
        set_test_input(node, 0, "")
        node.compute()
        
        assert node.values["success"].value == False
    
    def test_parse_with_custom_parser(self):
        node = HtmlParseNode(0, 0)
        set_test_input(node, 0, "<p>Test</p>")
        set_test_input(node, 1, "html.parser")
        node.compute()
        
        assert node.values["success"].value == True
    
    def test_code_generation(self):
        node = HtmlParseNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "from bs4 import BeautifulSoup" in code
        assert "parsed_html" in code


@pytest.mark.skipif(not BS4_AVAILABLE, reason="beautifulsoup4 not installed")
class TestHtmlSelectNode:
    """Test CSS selector functionality"""
    
    SAMPLE_HTML = """
    <div>
        <p class="first">First paragraph</p>
        <p class="second">Second paragraph</p>
        <span id="unique">Unique element</span>
    </div>
    """
    
    def test_select_single_element(self):
        node = HtmlSelectNode(0, 0)
        set_test_input(node, 0, self.SAMPLE_HTML)
        set_test_input(node, 1, ".first")
        set_test_input(node, 2, False)  # Single element
        node.compute()
        
        assert "First paragraph" in node.values["result"].value
        assert node.values["count"].value == 1
    
    def test_select_all_elements(self):
        node = HtmlSelectNode(0, 0)
        set_test_input(node, 0, self.SAMPLE_HTML)
        set_test_input(node, 1, "p")
        set_test_input(node, 2, True)  # All elements
        node.compute()
        
        result = node.values["result"].value
        assert isinstance(result, list)
        assert len(result) == 2
        assert node.values["count"].value == 2
    
    def test_select_by_id(self):
        node = HtmlSelectNode(0, 0)
        set_test_input(node, 0, self.SAMPLE_HTML)
        set_test_input(node, 1, "#unique")
        node.compute()
        
        assert "Unique element" in node.values["result"].value
    
    def test_select_no_match(self):
        node = HtmlSelectNode(0, 0)
        set_test_input(node, 0, self.SAMPLE_HTML)
        set_test_input(node, 1, ".nonexistent")
        node.compute()
        
        assert node.values["result"].value == ""
        assert node.values["count"].value == 0
    
    def test_code_generation(self):
        node = HtmlSelectNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "BeautifulSoup" in code
        assert "select" in code


@pytest.mark.skipif(not BS4_AVAILABLE, reason="beautifulsoup4 not installed")
class TestHtmlTextNode:
    """Test text extraction functionality"""
    
    def test_extract_text_from_html(self):
        node = HtmlTextNode(0, 0)
        set_test_input(node, 0, "<div><p>Hello</p><p>World</p></div>")
        node.compute()
        
        text = node.values["text"].value
        assert "Hello" in text
        assert "World" in text
    
    def test_extract_text_with_separator(self):
        node = HtmlTextNode(0, 0)
        set_test_input(node, 0, "<div><p>Hello</p><p>World</p></div>")
        set_test_input(node, 1, " | ")
        node.compute()
        
        assert " | " in node.values["text"].value
    
    def test_extract_text_without_stripping(self):
        node = HtmlTextNode(0, 0)
        set_test_input(node, 0, "<p>  Padded Text  </p>")
        set_test_input(node, 1, " ")
        set_test_input(node, 2, False)  # Don't strip
        node.compute()
        
        # Text should have whitespace
        text = node.values["text"].value
        assert "Padded Text" in text
    
    def test_code_generation(self):
        node = HtmlTextNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "get_text" in code


@pytest.mark.skipif(not BS4_AVAILABLE, reason="beautifulsoup4 not installed")
class TestHtmlAttributeNode:
    """Test attribute extraction functionality"""
    
    def test_extract_href_attribute(self):
        node = HtmlAttributeNode(0, 0)
        set_test_input(node, 0, '<a href="https://example.com">Link</a>')
        set_test_input(node, 1, "href")
        node.compute()
        
        assert node.values["value"].value == "https://example.com"
        assert node.values["exists"].value == True
    
    def test_extract_class_attribute(self):
        node = HtmlAttributeNode(0, 0)
        set_test_input(node, 0, '<div class="container main">Content</div>')
        set_test_input(node, 1, "class")
        node.compute()
        
        # Class can be a list
        value = node.values["value"].value
        assert node.values["exists"].value == True
        if isinstance(value, list):
            assert "container" in value
            assert "main" in value
    
    def test_extract_with_selector(self):
        html = '''
        <div id="outer">
            <a href="/first" class="link">First</a>
            <a href="/second" class="link">Second</a>
        </div>
        '''
        node = HtmlAttributeNode(0, 0)
        set_test_input(node, 0, html)
        set_test_input(node, 1, "href")
        set_test_input(node, 2, "a.link")
        node.compute()
        
        assert node.values["value"].value == "/first"  # First match
        assert node.values["exists"].value == True
    
    def test_attribute_not_found(self):
        node = HtmlAttributeNode(0, 0)
        set_test_input(node, 0, '<div>No attributes</div>')
        set_test_input(node, 1, "data-id")
        node.compute()
        
        assert node.values["exists"].value == False
    
    def test_code_generation(self):
        node = HtmlAttributeNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert ".get(" in code


@pytest.mark.skipif(not BS4_AVAILABLE, reason="beautifulsoup4 not installed")
class TestHtmlLinksNode:
    """Test link extraction functionality"""
    
    SAMPLE_HTML = '''
    <html>
        <body>
            <a href="https://example.com/page1">Page 1</a>
            <a href="/relative/path">Relative</a>
            <a href="page.html">Local</a>
            <a>No href</a>
        </body>
    </html>
    '''
    
    def test_extract_links(self):
        node = HtmlLinksNode(0, 0)
        set_test_input(node, 0, self.SAMPLE_HTML)
        node.compute()
        
        links = node.values["links"].value
        assert len(links) == 3
        assert "https://example.com/page1" in links
        assert node.values["count"].value == 3
    
    def test_extract_links_with_base_url(self):
        node = HtmlLinksNode(0, 0)
        set_test_input(node, 0, self.SAMPLE_HTML)
        set_test_input(node, 1, "a[href]")  # Default selector
        set_test_input(node, 2, "https://example.com")  # Base URL
        node.compute()
        
        links = node.values["links"].value
        # Relative links should be made absolute
        assert any("example.com/relative/path" in link for link in links)
    
    def test_extract_links_custom_selector(self):
        html = '''
        <div>
            <a href="/normal">Normal</a>
            <a href="/external" class="external">External</a>
        </div>
        '''
        node = HtmlLinksNode(0, 0)
        set_test_input(node, 0, html)
        set_test_input(node, 1, "a.external")
        node.compute()
        
        links = node.values["links"].value
        assert len(links) == 1
        assert "/external" in links[0]
    
    def test_code_generation(self):
        node = HtmlLinksNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "select" in code
        assert "urljoin" in code


@pytest.mark.skipif(not BS4_AVAILABLE, reason="beautifulsoup4 not installed")
class TestHtmlImagesNode:
    """Test image extraction functionality"""
    
    SAMPLE_HTML = '''
    <html>
        <body>
            <img src="https://example.com/image1.jpg" alt="Image 1">
            <img src="/images/local.png" alt="Local Image">
            <img src="relative.gif">
        </body>
    </html>
    '''
    
    def test_extract_images(self):
        node = HtmlImagesNode(0, 0)
        set_test_input(node, 0, self.SAMPLE_HTML)
        node.compute()
        
        images = node.values["images"].value
        sources = node.values["sources"].value
        
        assert len(images) == 3
        assert len(sources) == 3
        assert node.values["count"].value == 3
        
        # Check structure of images
        assert all("src" in img for img in images)
        assert all("alt" in img for img in images)
    
    def test_extract_images_with_base_url(self):
        node = HtmlImagesNode(0, 0)
        set_test_input(node, 0, self.SAMPLE_HTML)
        set_test_input(node, 1, "https://example.com")
        node.compute()
        
        sources = node.values["sources"].value
        # Relative URLs should be made absolute
        assert any("example.com/images/local.png" in src for src in sources)
    
    def test_extract_empty_html(self):
        node = HtmlImagesNode(0, 0)
        set_test_input(node, 0, "<div>No images</div>")
        node.compute()
        
        assert node.values["images"].value == []
        assert node.values["count"].value == 0
    
    def test_code_generation(self):
        node = HtmlImagesNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "find_all" in code
        assert "img" in code


@pytest.mark.skipif(not BS4_AVAILABLE, reason="beautifulsoup4 not installed")
class TestHtmlTableNode:
    """Test table extraction functionality"""
    
    SAMPLE_TABLE = '''
    <table>
        <thead>
            <tr><th>Name</th><th>Age</th><th>City</th></tr>
        </thead>
        <tbody>
            <tr><td>Alice</td><td>30</td><td>NYC</td></tr>
            <tr><td>Bob</td><td>25</td><td>LA</td></tr>
        </tbody>
    </table>
    '''
    
    def test_extract_table_with_headers(self):
        node = HtmlTableNode(0, 0)
        set_test_input(node, 0, self.SAMPLE_TABLE)
        set_test_input(node, 2, True)  # Include headers
        node.compute()
        
        rows = node.values["rows"].value
        headers = node.values["headers"].value
        
        assert headers == ["Name", "Age", "City"]
        assert len(rows) == 3  # Header + 2 data rows
        assert rows[0] == ["Name", "Age", "City"]
        assert node.values["row_count"].value == 2
    
    def test_extract_table_without_headers(self):
        node = HtmlTableNode(0, 0)
        set_test_input(node, 0, self.SAMPLE_TABLE)
        set_test_input(node, 2, False)  # Exclude headers
        node.compute()
        
        rows = node.values["rows"].value
        
        assert len(rows) == 2  # Only data rows
        assert rows[0] == ["Alice", "30", "NYC"]
    
    def test_extract_simple_table(self):
        simple_table = '''
        <table>
            <tr><td>A</td><td>B</td></tr>
            <tr><td>C</td><td>D</td></tr>
        </table>
        '''
        node = HtmlTableNode(0, 0)
        set_test_input(node, 0, simple_table)
        node.compute()
        
        rows = node.values["rows"].value
        assert len(rows) >= 2
    
    def test_no_table_found(self):
        node = HtmlTableNode(0, 0)
        set_test_input(node, 0, "<div>No table here</div>")
        node.compute()
        
        assert node.values["rows"].value == []
        assert node.values["row_count"].value == 0
    
    def test_custom_selector(self):
        html = '''
        <table class="data">
            <tr><td>Data 1</td></tr>
        </table>
        <table class="other">
            <tr><td>Other</td></tr>
        </table>
        '''
        node = HtmlTableNode(0, 0)
        set_test_input(node, 0, html)
        set_test_input(node, 1, "table.data")
        node.compute()
        
        rows = node.values["rows"].value
        assert any("Data 1" in str(row) for row in rows)
    
    def test_code_generation(self):
        node = HtmlTableNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "find_all('tr')" in code


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
