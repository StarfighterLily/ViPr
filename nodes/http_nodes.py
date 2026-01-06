"""
HTTP & Web Operations Nodes for ViPr

Provides nodes for HTTP requests and URL handling:
- HTTP GET/POST requests
- URL parsing and construction
- Query parameter building
- Response handling
- HTML parsing and web scraping (BeautifulSoup)
"""

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False

from urllib.parse import urlparse, parse_qs, urlencode, urlunparse, ParseResult
from nodes.base import Node
from type_system.value_types import (
    StringType, IntType, BoolType, DictType, ArrayType,
    AnyType, TypedValue, ErrorType
)


class HttpGetNode(Node):
    """Fetch data from URL using HTTP GET request
    
    Supports JSON response parsing and custom headers.
    Returns response body as string or parsed JSON dict.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 140, title="HTTP GET")
        self.add_input("url", [StringType()])
        self.add_input("headers", [DictType(), AnyType()])  # Optional headers dict
        self.add_input("timeout", [IntType()])  # Optional timeout in seconds
        self.add_output("response", [StringType(), DictType()])
        self.add_output("status_code", [IntType()])
        self.add_output("success", [BoolType()])
        self.display_value = "Not sent"
        self._update_socket_positions()
    
    def compute(self):
        if not REQUESTS_AVAILABLE:
            error_msg = "requests library not installed. Install with: pip install requests"
            self.set_output_safely("response", {"message": error_msg}, ErrorType())
            self.set_output_safely("status_code", 0, IntType())
            self.set_output_safely("success", False, BoolType())
            self.display_value = "Error: No requests lib"
            return
        
        error, url = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.set_output_safely("response", error.value, ErrorType())
            self.set_output_safely("status_code", 0, IntType())
            self.set_output_safely("success", False, BoolType())
            self.display_value = "Error"
            return
        
        if not url:
            self.set_output_safely("response", 
                {"message": "URL is required"}, ErrorType())
            self.set_output_safely("status_code", 0, IntType())
            self.set_output_safely("success", False, BoolType())
            self.display_value = "Error: No URL"
            return
        
        # Get optional headers
        headers_typed = self._get_input_value(1)
        headers = headers_typed.value if headers_typed and not headers_typed.is_error() else {}
        
        # Get optional timeout
        timeout_typed = self._get_input_value(2)
        timeout = timeout_typed.value if timeout_typed and not timeout_typed.is_error() else 30
        
        try:
            response = requests.get(url, headers=headers, timeout=timeout)
            status_code = response.status_code
            success = 200 <= status_code < 300
            
            # Try to parse as JSON, otherwise return as text
            try:
                response_data = response.json()
                self.set_output_safely("response", response_data, DictType())
            except:
                response_data = response.text
                self.set_output_safely("response", response_data, StringType())
            
            self.set_output_safely("status_code", status_code, IntType())
            self.set_output_safely("success", success, BoolType())
            self.display_value = f"Status: {status_code}"
            
        except requests.exceptions.Timeout:
            self.set_output_safely("response",
                {"message": f"Request timed out after {timeout}s"}, ErrorType())
            self.set_output_safely("status_code", 0, IntType())
            self.set_output_safely("success", False, BoolType())
            self.display_value = "Error: Timeout"
        except requests.exceptions.RequestException as e:
            self.set_output_safely("response",
                {"message": str(e)}, ErrorType())
            self.set_output_safely("status_code", 0, IntType())
            self.set_output_safely("success", False, BoolType())
            self.display_value = f"Error: {str(e)[:20]}"
        except Exception as e:
            self.set_output_safely("response",
                {"message": f"Unexpected error: {str(e)}"}, ErrorType())
            self.set_output_safely("status_code", 0, IntType())
            self.set_output_safely("success", False, BoolType())
            self.display_value = "Error"
    
    def get_code_variable_name(self):
        return "http_response"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        url_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        headers_var = variable_map.get(self.input_sockets[1].get('connected_to'), "{}")
        timeout_var = variable_map.get(self.input_sockets[2].get('connected_to'), "30")
        
        response_var = f"{self.get_code_variable_name()}_resp"
        status_var = f"{self.get_code_variable_name()}_status"
        success_var = f"{self.get_code_variable_name()}_success"
        
        variable_map[id(self)] = response_var
        
        code_lines = [
            f"{indent}import requests",
            f"{indent}{response_var}_obj = requests.get({url_var}, headers={headers_var}, timeout={timeout_var})",
            f"{indent}{status_var} = {response_var}_obj.status_code",
            f"{indent}{success_var} = 200 <= {status_var} < 300",
            f"{indent}try:",
            f"{indent}    {response_var} = {response_var}_obj.json()",
            f"{indent}except:",
            f"{indent}    {response_var} = {response_var}_obj.text"
        ]
        return "\n".join(code_lines)


class HttpPostNode(Node):
    """Send data to URL using HTTP POST request
    
    Supports JSON payload and custom headers.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 160, title="HTTP POST")
        self.add_input("url", [StringType()])
        self.add_input("data", [DictType(), StringType(), AnyType()])
        self.add_input("headers", [DictType(), AnyType()])  # Optional headers dict
        self.add_input("timeout", [IntType()])  # Optional timeout in seconds
        self.add_output("response", [StringType(), DictType()])
        self.add_output("status_code", [IntType()])
        self.add_output("success", [BoolType()])
        self.display_value = "Not sent"
        self._update_socket_positions()
    
    def compute(self):
        if not REQUESTS_AVAILABLE:
            error_msg = "requests library not installed. Install with: pip install requests"
            self.set_output_safely("response", {"message": error_msg}, ErrorType())
            self.set_output_safely("status_code", 0, IntType())
            self.set_output_safely("success", False, BoolType())
            self.display_value = "Error: No requests lib"
            return
        
        error, url, data = self.get_inputs_safely(0, 1, defaults=["", {}])
        if error:
            self.set_output_safely("response", error.value, ErrorType())
            self.set_output_safely("status_code", 0, IntType())
            self.set_output_safely("success", False, BoolType())
            self.display_value = "Error"
            return
        
        if not url:
            self.set_output_safely("response",
                {"message": "URL is required"}, ErrorType())
            self.set_output_safely("status_code", 0, IntType())
            self.set_output_safely("success", False, BoolType())
            self.display_value = "Error: No URL"
            return
        
        # Get optional headers
        headers_typed = self._get_input_value(2)
        headers = headers_typed.value if headers_typed and not headers_typed.is_error() else {}
        
        # Get optional timeout
        timeout_typed = self._get_input_value(3)
        timeout = timeout_typed.value if timeout_typed and not timeout_typed.is_error() else 30
        
        try:
            # If data is dict, send as JSON; otherwise send as string
            if isinstance(data, dict):
                response = requests.post(url, json=data, headers=headers, timeout=timeout)
            else:
                response = requests.post(url, data=str(data), headers=headers, timeout=timeout)
            
            status_code = response.status_code
            success = 200 <= status_code < 300
            
            # Try to parse response as JSON, otherwise return as text
            try:
                response_data = response.json()
                self.set_output_safely("response", response_data, DictType())
            except:
                response_data = response.text
                self.set_output_safely("response", response_data, StringType())
            
            self.set_output_safely("status_code", status_code, IntType())
            self.set_output_safely("success", success, BoolType())
            self.display_value = f"Status: {status_code}"
            
        except requests.exceptions.Timeout:
            self.set_output_safely("response",
                {"message": f"Request timed out after {timeout}s"}, ErrorType())
            self.set_output_safely("status_code", 0, IntType())
            self.set_output_safely("success", False, BoolType())
            self.display_value = "Error: Timeout"
        except requests.exceptions.RequestException as e:
            self.set_output_safely("response",
                {"message": str(e)}, ErrorType())
            self.set_output_safely("status_code", 0, IntType())
            self.set_output_safely("success", False, BoolType())
            self.display_value = f"Error: {str(e)[:20]}"
        except Exception as e:
            self.set_output_safely("response",
                {"message": f"Unexpected error: {str(e)}"}, ErrorType())
            self.set_output_safely("status_code", 0, IntType())
            self.set_output_safely("success", False, BoolType())
            self.display_value = "Error"
    
    def get_code_variable_name(self):
        return "http_post_response"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        url_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        data_var = variable_map.get(self.input_sockets[1].get('connected_to'), "{}")
        headers_var = variable_map.get(self.input_sockets[2].get('connected_to'), "{}")
        timeout_var = variable_map.get(self.input_sockets[3].get('connected_to'), "30")
        
        response_var = f"{self.get_code_variable_name()}_resp"
        status_var = f"{self.get_code_variable_name()}_status"
        success_var = f"{self.get_code_variable_name()}_success"
        
        variable_map[id(self)] = response_var
        
        code_lines = [
            f"{indent}import requests",
            f"{indent}if isinstance({data_var}, dict):",
            f"{indent}    {response_var}_obj = requests.post({url_var}, json={data_var}, headers={headers_var}, timeout={timeout_var})",
            f"{indent}else:",
            f"{indent}    {response_var}_obj = requests.post({url_var}, data=str({data_var}), headers={headers_var}, timeout={timeout_var})",
            f"{indent}{status_var} = {response_var}_obj.status_code",
            f"{indent}{success_var} = 200 <= {status_var} < 300",
            f"{indent}try:",
            f"{indent}    {response_var} = {response_var}_obj.json()",
            f"{indent}except:",
            f"{indent}    {response_var} = {response_var}_obj.text"
        ]
        return "\n".join(code_lines)


class UrlParseNode(Node):
    """Parse URL into components (scheme, netloc, path, query, etc.)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 180, title="URL Parse")
        self.add_input("url", [StringType()])
        self.add_output("scheme", [StringType()])  # http, https, etc.
        self.add_output("netloc", [StringType()])  # domain:port
        self.add_output("path", [StringType()])    # /path/to/resource
        self.add_output("query", [DictType()])     # Query parameters as dict
        self.add_output("fragment", [StringType()]) # #anchor
        self.add_output("valid", [BoolType()])
        self.display_value = "Not parsed"
        self._update_socket_positions()
    
    def compute(self):
        error, url = self.get_inputs_safely(0, defaults=[""])
        if error:
            self._set_empty_outputs()
            self.display_value = "Error"
            return
        
        if not url:
            self._set_empty_outputs()
            self.display_value = "Empty URL"
            return
        
        try:
            parsed = urlparse(url)
            query_dict = {k: v[0] if len(v) == 1 else v 
                         for k, v in parse_qs(parsed.query).items()}
            
            self.set_output_safely("scheme", parsed.scheme, StringType())
            self.set_output_safely("netloc", parsed.netloc, StringType())
            self.set_output_safely("path", parsed.path, StringType())
            self.set_output_safely("query", query_dict, DictType())
            self.set_output_safely("fragment", parsed.fragment, StringType())
            self.set_output_safely("valid", bool(parsed.scheme and parsed.netloc), BoolType())
            
            self.display_value = f"{parsed.scheme}://{parsed.netloc}"
            
        except Exception as e:
            self._set_empty_outputs()
            self.display_value = f"Error: {str(e)[:20]}"
    
    def _set_empty_outputs(self):
        """Set all outputs to empty/default values"""
        self.set_output_safely("scheme", "", StringType())
        self.set_output_safely("netloc", "", StringType())
        self.set_output_safely("path", "", StringType())
        self.set_output_safely("query", {}, DictType())
        self.set_output_safely("fragment", "", StringType())
        self.set_output_safely("valid", False, BoolType())
    
    def get_code_variable_name(self):
        return "parsed_url"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        url_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        
        scheme_var = f"{self.get_code_variable_name()}_scheme"
        netloc_var = f"{self.get_code_variable_name()}_netloc"
        path_var = f"{self.get_code_variable_name()}_path"
        query_var = f"{self.get_code_variable_name()}_query"
        fragment_var = f"{self.get_code_variable_name()}_fragment"
        valid_var = f"{self.get_code_variable_name()}_valid"
        
        variable_map[id(self)] = self.get_code_variable_name()
        
        code_lines = [
            f"{indent}from urllib.parse import urlparse, parse_qs",
            f"{indent}{self.get_code_variable_name()} = urlparse({url_var})",
            f"{indent}{scheme_var} = {self.get_code_variable_name()}.scheme",
            f"{indent}{netloc_var} = {self.get_code_variable_name()}.netloc",
            f"{indent}{path_var} = {self.get_code_variable_name()}.path",
            f"{indent}{query_var} = {{k: v[0] if len(v) == 1 else v for k, v in parse_qs({self.get_code_variable_name()}.query).items()}}",
            f"{indent}{fragment_var} = {self.get_code_variable_name()}.fragment",
            f"{indent}{valid_var} = bool({self.get_code_variable_name()}.scheme and {self.get_code_variable_name()}.netloc)"
        ]
        return "\n".join(code_lines)


class UrlBuildNode(Node):
    """Build URL from components (scheme, netloc, path, query, fragment)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 160, title="URL Build")
        self.add_input("scheme", [StringType()])    # http, https, etc.
        self.add_input("netloc", [StringType()])    # domain:port
        self.add_input("path", [StringType()])      # /path/to/resource
        self.add_input("query", [DictType(), StringType()])  # Query params
        self.add_input("fragment", [StringType()])  # #anchor
        self.add_output("url", [StringType()])
        self.display_value = "Not built"
        self._update_socket_positions()
    
    def compute(self):
        error, scheme, netloc, path = self.get_inputs_safely(0, 1, 2, defaults=["https", "", ""])
        if error:
            self.set_output_safely("url", error.value, ErrorType())
            self.display_value = "Error"
            return
        
        # Get optional query params
        query_typed = self._get_input_value(3)
        if query_typed and not query_typed.is_error():
            query_val = query_typed.value
            if isinstance(query_val, dict):
                query_str = urlencode(query_val)
            else:
                query_str = str(query_val)
        else:
            query_str = ""
        
        # Get optional fragment
        fragment_typed = self._get_input_value(4)
        fragment = fragment_typed.value if fragment_typed and not fragment_typed.is_error() else ""
        
        try:
            # Build URL using urlunparse (takes 6-tuple)
            url = urlunparse((scheme, netloc, path, "", query_str, fragment))
            self.set_output_safely("url", url, StringType())
            self.display_value = url[:30] + ("..." if len(url) > 30 else "")
            
        except Exception as e:
            self.set_output_safely("url",
                {"message": f"Error building URL: {str(e)}"}, ErrorType())
            self.display_value = "Error"
    
    def get_code_variable_name(self):
        return "built_url"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        scheme_var = variable_map.get(self.input_sockets[0].get('connected_to'), "'https'")
        netloc_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        path_var = variable_map.get(self.input_sockets[2].get('connected_to'), "''")
        query_var = variable_map.get(self.input_sockets[3].get('connected_to'), "''")
        fragment_var = variable_map.get(self.input_sockets[4].get('connected_to'), "''")
        
        url_var = self.get_code_variable_name()
        variable_map[id(self)] = url_var
        
        code_lines = [
            f"{indent}from urllib.parse import urlunparse, urlencode",
            f"{indent}{url_var}_query = urlencode({query_var}) if isinstance({query_var}, dict) else str({query_var})",
            f"{indent}{url_var} = urlunparse(({scheme_var}, {netloc_var}, {path_var}, '', {url_var}_query, {fragment_var}))"
        ]
        return "\n".join(code_lines)


class QueryParamBuilderNode(Node):
    """Build query parameter string from key-value pairs"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="Query Builder")
        self.add_input("params", [DictType()])
        self.add_input("encode", [BoolType()])  # URL encode values
        self.add_output("query_string", [StringType()])
        self.add_output("param_dict", [DictType()])  # Pass through the dict
        self.display_value = "Empty"
        self._update_socket_positions()
    
    def compute(self):
        error, params = self.get_inputs_safely(0, defaults=[{}])
        if error:
            self.set_output_safely("query_string", error.value, ErrorType())
            self.set_output_safely("param_dict", {}, DictType())
            self.display_value = "Error"
            return
        
        # Get optional encode flag
        encode_typed = self._get_input_value(1)
        encode = encode_typed.value if encode_typed and not encode_typed.is_error() else True
        
        if not isinstance(params, dict):
            self.set_output_safely("query_string",
                {"message": "Params must be a dict"}, ErrorType())
            self.set_output_safely("param_dict", {}, DictType())
            self.display_value = "Error: Not dict"
            return
        
        try:
            if encode:
                query_string = urlencode(params)
            else:
                # Manual construction without encoding
                query_string = "&".join(f"{k}={v}" for k, v in params.items())
            
            self.set_output_safely("query_string", query_string, StringType())
            self.set_output_safely("param_dict", params, DictType())
            self.display_value = query_string[:30] + ("..." if len(query_string) > 30 else "")
            
        except Exception as e:
            self.set_output_safely("query_string",
                {"message": f"Error encoding params: {str(e)}"}, ErrorType())
            self.set_output_safely("param_dict", params, DictType())
            self.display_value = "Error"
    
    def get_code_variable_name(self):
        return "query_string"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        params_var = variable_map.get(self.input_sockets[0].get('connected_to'), "{}")
        encode_var = variable_map.get(self.input_sockets[1].get('connected_to'), "True")
        
        query_var = self.get_code_variable_name()
        variable_map[id(self)] = query_var
        
        code_lines = [
            f"{indent}from urllib.parse import urlencode",
            f"{indent}if {encode_var}:",
            f"{indent}    {query_var} = urlencode({params_var})",
            f"{indent}else:",
            f"{indent}    {query_var} = '&'.join(f'{{k}}={{v}}' for k, v in {params_var}.items())"
        ]
        return "\n".join(code_lines)


class HttpHeadersNode(Node):
    """Create HTTP headers dictionary with common headers"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 140, title="HTTP Headers")
        self.add_input("content_type", [StringType()])
        self.add_input("authorization", [StringType()])
        self.add_input("user_agent", [StringType()])
        self.add_input("custom", [DictType()])  # Additional custom headers
        self.add_output("headers", [DictType()])
        self.display_value = "No headers"
        self._update_socket_positions()
    
    def compute(self):
        headers = {}
        
        # Get optional content type
        ct_typed = self._get_input_value(0)
        if ct_typed and not ct_typed.is_error() and ct_typed.value:
            headers["Content-Type"] = ct_typed.value
        
        # Get optional authorization
        auth_typed = self._get_input_value(1)
        if auth_typed and not auth_typed.is_error() and auth_typed.value:
            headers["Authorization"] = auth_typed.value
        
        # Get optional user agent
        ua_typed = self._get_input_value(2)
        if ua_typed and not ua_typed.is_error() and ua_typed.value:
            headers["User-Agent"] = ua_typed.value
        
        # Merge custom headers
        custom_typed = self._get_input_value(3)
        if custom_typed and not custom_typed.is_error() and isinstance(custom_typed.value, dict):
            headers.update(custom_typed.value)
        
        self.set_output_safely("headers", headers, DictType())
        self.display_value = f"{len(headers)} headers"
    
    def get_code_variable_name(self):
        return "http_headers"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        ct_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        auth_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        ua_var = variable_map.get(self.input_sockets[2].get('connected_to'), "''")
        custom_var = variable_map.get(self.input_sockets[3].get('connected_to'), "{}")
        
        headers_var = self.get_code_variable_name()
        variable_map[id(self)] = headers_var
        
        code_lines = [
            f"{indent}{headers_var} = {{}}",
            f"{indent}if {ct_var}:",
            f"{indent}    {headers_var}['Content-Type'] = {ct_var}",
            f"{indent}if {auth_var}:",
            f"{indent}    {headers_var}['Authorization'] = {auth_var}",
            f"{indent}if {ua_var}:",
            f"{indent}    {headers_var}['User-Agent'] = {ua_var}",
            f"{indent}if isinstance({custom_var}, dict):",
            f"{indent}    {headers_var}.update({custom_var})"
        ]
        return "\n".join(code_lines)


# =============================================================================
# HTML Parsing Nodes (BeautifulSoup-based)
# =============================================================================


class HtmlParseNode(Node):
    """Parse HTML string into a searchable document
    
    Converts HTML text into a parsed document object that can be
    queried with CSS selectors or other extraction methods.
    Returns the parsed soup as a string representation for chaining.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="HTML Parse")
        self.add_input("html", [StringType()])
        self.add_input("parser", [StringType()])  # Optional: html.parser, lxml, html5lib
        self.add_output("document", [StringType()])  # Parsed HTML for chaining
        self.add_output("success", [BoolType()])
        self.display_value = "Not parsed"
        self._update_socket_positions()
    
    def compute(self):
        if not BS4_AVAILABLE:
            error_msg = "beautifulsoup4 not installed. Install with: pip install beautifulsoup4"
            self.set_output_safely("document", error_msg, ErrorType())
            self.set_output_safely("success", False, BoolType())
            self.display_value = "Error: No bs4"
            return
        
        error, html = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.set_output_safely("document", error.value, ErrorType())
            self.set_output_safely("success", False, BoolType())
            self.display_value = "Error"
            return
        
        if not html:
            self.set_output_safely("document", "", StringType())
            self.set_output_safely("success", False, BoolType())
            self.display_value = "No HTML"
            return
        
        # Get optional parser type
        parser_typed = self._get_input_value(1)
        parser = parser_typed.value if parser_typed and not parser_typed.is_error() and parser_typed.value else "html.parser"
        
        try:
            soup = BeautifulSoup(html, parser)
            # Store as prettified string for display and chaining
            parsed_html = str(soup)
            self.set_output_safely("document", parsed_html, StringType())
            self.set_output_safely("success", True, BoolType())
            # Count elements for display
            element_count = len(soup.find_all())
            self.display_value = f"{element_count} elements"
        except Exception as e:
            self.set_output_safely("document", str(e), ErrorType())
            self.set_output_safely("success", False, BoolType())
            self.display_value = "Parse error"
    
    def get_code_variable_name(self):
        return "parsed_html"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        html_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        parser_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'html.parser'")
        
        doc_var = self.get_code_variable_name()
        variable_map[id(self)] = doc_var
        
        code_lines = [
            f"{indent}from bs4 import BeautifulSoup",
            f"{indent}_soup = BeautifulSoup({html_var}, {parser_var} or 'html.parser')",
            f"{indent}{doc_var} = str(_soup)"
        ]
        return "\n".join(code_lines)


class HtmlSelectNode(Node):
    """Select elements from HTML using CSS selectors
    
    Uses CSS selector syntax to find matching elements.
    Returns the first match or all matches based on mode.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="HTML Select")
        self.add_input("html", [StringType()])
        self.add_input("selector", [StringType()])  # CSS selector
        self.add_input("all", [BoolType()])  # Find all vs first
        self.add_output("result", [StringType(), ArrayType()])  # Element HTML or list of HTML
        self.add_output("count", [IntType()])
        self.display_value = "No selection"
        self._update_socket_positions()
    
    def compute(self):
        if not BS4_AVAILABLE:
            error_msg = "beautifulsoup4 not installed. Install with: pip install beautifulsoup4"
            self.set_output_safely("result", error_msg, ErrorType())
            self.set_output_safely("count", 0, IntType())
            self.display_value = "Error: No bs4"
            return
        
        error, html, selector = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.set_output_safely("result", error.value, ErrorType())
            self.set_output_safely("count", 0, IntType())
            self.display_value = "Error"
            return
        
        if not html or not selector:
            self.set_output_safely("result", "", StringType())
            self.set_output_safely("count", 0, IntType())
            self.display_value = "Missing input"
            return
        
        # Get find_all mode
        find_all_typed = self._get_input_value(2)
        find_all = find_all_typed.value if find_all_typed and not find_all_typed.is_error() else False
        
        try:
            soup = BeautifulSoup(html, "html.parser")
            
            if find_all:
                elements = soup.select(selector)
                result = [str(el) for el in elements]
                count = len(result)
                self.set_output_safely("result", result, ArrayType())
            else:
                element = soup.select_one(selector)
                if element:
                    result = str(element)
                    count = 1
                else:
                    result = ""
                    count = 0
                self.set_output_safely("result", result, StringType())
            
            self.set_output_safely("count", count, IntType())
            self.display_value = f"{count} found"
            
        except Exception as e:
            self.set_output_safely("result", str(e), ErrorType())
            self.set_output_safely("count", 0, IntType())
            self.display_value = "Selector error"
    
    def get_code_variable_name(self):
        return "selected_html"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        html_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        selector_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        all_var = variable_map.get(self.input_sockets[2].get('connected_to'), "False")
        
        result_var = self.get_code_variable_name()
        variable_map[id(self)] = result_var
        
        code_lines = [
            f"{indent}from bs4 import BeautifulSoup",
            f"{indent}_soup = BeautifulSoup({html_var}, 'html.parser')",
            f"{indent}if {all_var}:",
            f"{indent}    {result_var} = [str(el) for el in _soup.select({selector_var})]",
            f"{indent}else:",
            f"{indent}    _el = _soup.select_one({selector_var})",
            f"{indent}    {result_var} = str(_el) if _el else ''"
        ]
        return "\n".join(code_lines)


class HtmlTextNode(Node):
    """Extract text content from HTML elements
    
    Strips all HTML tags and returns plain text content.
    Optionally strips whitespace and separates with custom delimiter.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="HTML Text")
        self.add_input("html", [StringType()])
        self.add_input("separator", [StringType()])  # Optional separator between elements
        self.add_input("strip", [BoolType()])  # Strip whitespace
        self.add_output("text", [StringType()])
        self.display_value = "No text"
        self._update_socket_positions()
    
    def compute(self):
        if not BS4_AVAILABLE:
            error_msg = "beautifulsoup4 not installed. Install with: pip install beautifulsoup4"
            self.set_output_safely("text", error_msg, ErrorType())
            self.display_value = "Error: No bs4"
            return
        
        error, html = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.set_output_safely("text", error.value, ErrorType())
            self.display_value = "Error"
            return
        
        if not html:
            self.set_output_safely("text", "", StringType())
            self.display_value = "No HTML"
            return
        
        # Get optional separator
        sep_typed = self._get_input_value(1)
        separator = sep_typed.value if sep_typed and not sep_typed.is_error() and sep_typed.value is not None else " "
        
        # Get strip mode
        strip_typed = self._get_input_value(2)
        strip_ws = strip_typed.value if strip_typed and not strip_typed.is_error() else True
        
        try:
            soup = BeautifulSoup(html, "html.parser")
            text = soup.get_text(separator=separator, strip=strip_ws)
            self.set_output_safely("text", text, StringType())
            self.display_value = f"{len(text)} chars"
        except Exception as e:
            self.set_output_safely("text", str(e), ErrorType())
            self.display_value = "Extract error"
    
    def get_code_variable_name(self):
        return "extracted_text"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        html_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        sep_var = variable_map.get(self.input_sockets[1].get('connected_to'), "' '")
        strip_var = variable_map.get(self.input_sockets[2].get('connected_to'), "True")
        
        text_var = self.get_code_variable_name()
        variable_map[id(self)] = text_var
        
        code_lines = [
            f"{indent}from bs4 import BeautifulSoup",
            f"{indent}_soup = BeautifulSoup({html_var}, 'html.parser')",
            f"{indent}{text_var} = _soup.get_text(separator={sep_var} or ' ', strip={strip_var})"
        ]
        return "\n".join(code_lines)


class HtmlAttributeNode(Node):
    """Extract attribute value from an HTML element
    
    Gets the value of a specific attribute (href, src, class, id, etc.)
    from the first matching element or from provided HTML.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="HTML Attribute")
        self.add_input("html", [StringType()])
        self.add_input("attribute", [StringType()])  # Attribute name
        self.add_input("selector", [StringType()])  # Optional CSS selector
        self.add_output("value", [StringType(), ArrayType()])
        self.add_output("exists", [BoolType()])
        self.display_value = "No attribute"
        self._update_socket_positions()
    
    def compute(self):
        if not BS4_AVAILABLE:
            error_msg = "beautifulsoup4 not installed. Install with: pip install beautifulsoup4"
            self.set_output_safely("value", error_msg, ErrorType())
            self.set_output_safely("exists", False, BoolType())
            self.display_value = "Error: No bs4"
            return
        
        error, html, attribute = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.set_output_safely("value", error.value, ErrorType())
            self.set_output_safely("exists", False, BoolType())
            self.display_value = "Error"
            return
        
        if not html or not attribute:
            self.set_output_safely("value", "", StringType())
            self.set_output_safely("exists", False, BoolType())
            self.display_value = "Missing input"
            return
        
        # Get optional selector
        selector_typed = self._get_input_value(2)
        selector = selector_typed.value if selector_typed and not selector_typed.is_error() and selector_typed.value else None
        
        try:
            soup = BeautifulSoup(html, "html.parser")
            
            if selector:
                element = soup.select_one(selector)
            else:
                # Get the first element (root element of parsed HTML)
                element = soup.find()
            
            if element and element.has_attr(attribute):
                attr_value = element.get(attribute)
                # Handle list attributes like class
                if isinstance(attr_value, list):
                    self.set_output_safely("value", attr_value, ArrayType())
                else:
                    self.set_output_safely("value", str(attr_value), StringType())
                self.set_output_safely("exists", True, BoolType())
                display_val = str(attr_value)[:20]
                self.display_value = display_val + ("..." if len(str(attr_value)) > 20 else "")
            else:
                self.set_output_safely("value", "", StringType())
                self.set_output_safely("exists", False, BoolType())
                self.display_value = "Not found"
                
        except Exception as e:
            self.set_output_safely("value", str(e), ErrorType())
            self.set_output_safely("exists", False, BoolType())
            self.display_value = "Attr error"
    
    def get_code_variable_name(self):
        return "attr_value"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        html_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        attr_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        selector_var = variable_map.get(self.input_sockets[2].get('connected_to'), "None")
        
        result_var = self.get_code_variable_name()
        variable_map[id(self)] = result_var
        
        code_lines = [
            f"{indent}from bs4 import BeautifulSoup",
            f"{indent}_soup = BeautifulSoup({html_var}, 'html.parser')",
            f"{indent}_el = _soup.select_one({selector_var}) if {selector_var} else _soup.find()",
            f"{indent}{result_var} = _el.get({attr_var}, '') if _el else ''"
        ]
        return "\n".join(code_lines)


class HtmlLinksNode(Node):
    """Extract all links (href attributes) from HTML
    
    Finds all anchor tags and extracts their href values.
    Optionally filters by CSS selector or makes URLs absolute.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="HTML Links")
        self.add_input("html", [StringType()])
        self.add_input("selector", [StringType()])  # Optional selector (default: a[href])
        self.add_input("base_url", [StringType()])  # Optional base URL for relative links
        self.add_output("links", [ArrayType()])
        self.add_output("count", [IntType()])
        self.display_value = "No links"
        self._update_socket_positions()
    
    def compute(self):
        if not BS4_AVAILABLE:
            error_msg = "beautifulsoup4 not installed. Install with: pip install beautifulsoup4"
            self.set_output_safely("links", [error_msg], ErrorType())
            self.set_output_safely("count", 0, IntType())
            self.display_value = "Error: No bs4"
            return
        
        error, html = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.set_output_safely("links", [], ErrorType())
            self.set_output_safely("count", 0, IntType())
            self.display_value = "Error"
            return
        
        if not html:
            self.set_output_safely("links", [], ArrayType())
            self.set_output_safely("count", 0, IntType())
            self.display_value = "No HTML"
            return
        
        # Get optional selector
        selector_typed = self._get_input_value(1)
        selector = selector_typed.value if selector_typed and not selector_typed.is_error() and selector_typed.value else "a[href]"
        
        # Get optional base URL
        base_typed = self._get_input_value(2)
        base_url = base_typed.value if base_typed and not base_typed.is_error() and base_typed.value else None
        
        try:
            soup = BeautifulSoup(html, "html.parser")
            elements = soup.select(selector)
            
            links = []
            for el in elements:
                href = el.get("href", "")
                if href:
                    # Make absolute if base_url provided
                    if base_url and not href.startswith(("http://", "https://", "//")):
                        from urllib.parse import urljoin
                        href = urljoin(base_url, href)
                    links.append(href)
            
            self.set_output_safely("links", links, ArrayType())
            self.set_output_safely("count", len(links), IntType())
            self.display_value = f"{len(links)} links"
            
        except Exception as e:
            self.set_output_safely("links", [], ErrorType())
            self.set_output_safely("count", 0, IntType())
            self.display_value = "Extract error"
    
    def get_code_variable_name(self):
        return "extracted_links"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        html_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        selector_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'a[href]'")
        base_var = variable_map.get(self.input_sockets[2].get('connected_to'), "None")
        
        result_var = self.get_code_variable_name()
        variable_map[id(self)] = result_var
        
        code_lines = [
            f"{indent}from bs4 import BeautifulSoup",
            f"{indent}from urllib.parse import urljoin",
            f"{indent}_soup = BeautifulSoup({html_var}, 'html.parser')",
            f"{indent}_selector = {selector_var} or 'a[href]'",
            f"{indent}{result_var} = []",
            f"{indent}for _el in _soup.select(_selector):",
            f"{indent}    _href = _el.get('href', '')",
            f"{indent}    if _href:",
            f"{indent}        if {base_var} and not _href.startswith(('http://', 'https://', '//')):",
            f"{indent}            _href = urljoin({base_var}, _href)",
            f"{indent}        {result_var}.append(_href)"
        ]
        return "\n".join(code_lines)


class HtmlImagesNode(Node):
    """Extract all image sources from HTML
    
    Finds all img tags and extracts their src and alt values.
    Optionally makes URLs absolute.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="HTML Images")
        self.add_input("html", [StringType()])
        self.add_input("base_url", [StringType()])  # Optional base URL for relative links
        self.add_output("images", [ArrayType()])  # List of {src, alt} dicts
        self.add_output("sources", [ArrayType()])  # Just src URLs
        self.add_output("count", [IntType()])
        self.display_value = "No images"
        self._update_socket_positions()
    
    def compute(self):
        if not BS4_AVAILABLE:
            error_msg = "beautifulsoup4 not installed. Install with: pip install beautifulsoup4"
            self.set_output_safely("images", [error_msg], ErrorType())
            self.set_output_safely("sources", [], ArrayType())
            self.set_output_safely("count", 0, IntType())
            self.display_value = "Error: No bs4"
            return
        
        error, html = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.set_output_safely("images", [], ErrorType())
            self.set_output_safely("sources", [], ArrayType())
            self.set_output_safely("count", 0, IntType())
            self.display_value = "Error"
            return
        
        if not html:
            self.set_output_safely("images", [], ArrayType())
            self.set_output_safely("sources", [], ArrayType())
            self.set_output_safely("count", 0, IntType())
            self.display_value = "No HTML"
            return
        
        # Get optional base URL
        base_typed = self._get_input_value(1)
        base_url = base_typed.value if base_typed and not base_typed.is_error() and base_typed.value else None
        
        try:
            soup = BeautifulSoup(html, "html.parser")
            img_tags = soup.find_all("img")
            
            images = []
            sources = []
            for img in img_tags:
                src = img.get("src", "")
                if src:
                    # Make absolute if base_url provided
                    if base_url and not src.startswith(("http://", "https://", "//", "data:")):
                        from urllib.parse import urljoin
                        src = urljoin(base_url, src)
                    
                    alt = img.get("alt", "")
                    images.append({"src": src, "alt": alt})
                    sources.append(src)
            
            self.set_output_safely("images", images, ArrayType())
            self.set_output_safely("sources", sources, ArrayType())
            self.set_output_safely("count", len(images), IntType())
            self.display_value = f"{len(images)} images"
            
        except Exception as e:
            self.set_output_safely("images", [], ErrorType())
            self.set_output_safely("sources", [], ArrayType())
            self.set_output_safely("count", 0, IntType())
            self.display_value = "Extract error"
    
    def get_code_variable_name(self):
        return "extracted_images"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        html_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        base_var = variable_map.get(self.input_sockets[1].get('connected_to'), "None")
        
        result_var = self.get_code_variable_name()
        variable_map[id(self)] = result_var
        
        code_lines = [
            f"{indent}from bs4 import BeautifulSoup",
            f"{indent}from urllib.parse import urljoin",
            f"{indent}_soup = BeautifulSoup({html_var}, 'html.parser')",
            f"{indent}{result_var} = []",
            f"{indent}for _img in _soup.find_all('img'):",
            f"{indent}    _src = _img.get('src', '')",
            f"{indent}    if _src:",
            f"{indent}        if {base_var} and not _src.startswith(('http://', 'https://', '//', 'data:')):",
            f"{indent}            _src = urljoin({base_var}, _src)",
            f"{indent}        {result_var}.append({{'src': _src, 'alt': _img.get('alt', '')}})"
        ]
        return "\n".join(code_lines)


class HtmlTableNode(Node):
    """Extract table data from HTML as array of rows
    
    Parses HTML table and returns data as 2D array.
    Optionally includes headers as first row.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="HTML Table")
        self.add_input("html", [StringType()])
        self.add_input("selector", [StringType()])  # Optional table selector
        self.add_input("include_headers", [BoolType()])  # Include thead
        self.add_output("rows", [ArrayType()])  # 2D array of cell values
        self.add_output("headers", [ArrayType()])  # Header row if present
        self.add_output("row_count", [IntType()])
        self.display_value = "No table"
        self._update_socket_positions()
    
    def compute(self):
        if not BS4_AVAILABLE:
            error_msg = "beautifulsoup4 not installed. Install with: pip install beautifulsoup4"
            self.set_output_safely("rows", [error_msg], ErrorType())
            self.set_output_safely("headers", [], ArrayType())
            self.set_output_safely("row_count", 0, IntType())
            self.display_value = "Error: No bs4"
            return
        
        error, html = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.set_output_safely("rows", [], ErrorType())
            self.set_output_safely("headers", [], ArrayType())
            self.set_output_safely("row_count", 0, IntType())
            self.display_value = "Error"
            return
        
        if not html:
            self.set_output_safely("rows", [], ArrayType())
            self.set_output_safely("headers", [], ArrayType())
            self.set_output_safely("row_count", 0, IntType())
            self.display_value = "No HTML"
            return
        
        # Get optional selector
        selector_typed = self._get_input_value(1)
        selector = selector_typed.value if selector_typed and not selector_typed.is_error() and selector_typed.value else "table"
        
        # Get include_headers mode
        inc_headers_typed = self._get_input_value(2)
        include_headers = inc_headers_typed.value if inc_headers_typed and not inc_headers_typed.is_error() else True
        
        try:
            soup = BeautifulSoup(html, "html.parser")
            table = soup.select_one(selector)
            
            if not table:
                self.set_output_safely("rows", [], ArrayType())
                self.set_output_safely("headers", [], ArrayType())
                self.set_output_safely("row_count", 0, IntType())
                self.display_value = "No table found"
                return
            
            # Extract headers
            headers = []
            thead = table.find("thead")
            if thead:
                header_cells = thead.find_all(["th", "td"])
                headers = [cell.get_text(strip=True) for cell in header_cells]
            else:
                # Try first row with th elements
                first_row = table.find("tr")
                if first_row:
                    ths = first_row.find_all("th")
                    if ths:
                        headers = [th.get_text(strip=True) for th in ths]
            
            # Extract body rows
            rows = []
            tbody = table.find("tbody") or table
            for tr in tbody.find_all("tr"):
                cells = tr.find_all(["td", "th"])
                if cells:
                    # Skip header row if it's in tbody
                    if not headers or [c.get_text(strip=True) for c in cells] != headers:
                        row = [cell.get_text(strip=True) for cell in cells]
                        rows.append(row)
            
            # Optionally prepend headers to rows
            if include_headers and headers:
                all_rows = [headers] + rows
            else:
                all_rows = rows
            
            self.set_output_safely("rows", all_rows, ArrayType())
            self.set_output_safely("headers", headers, ArrayType())
            self.set_output_safely("row_count", len(rows), IntType())
            self.display_value = f"{len(rows)}x{len(headers) if headers else '?'}"
            
        except Exception as e:
            self.set_output_safely("rows", [], ErrorType())
            self.set_output_safely("headers", [], ArrayType())
            self.set_output_safely("row_count", 0, IntType())
            self.display_value = "Table error"
    
    def get_code_variable_name(self):
        return "table_rows"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        html_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        selector_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'table'")
        inc_header_var = variable_map.get(self.input_sockets[2].get('connected_to'), "True")
        
        result_var = self.get_code_variable_name()
        variable_map[id(self)] = result_var
        
        code_lines = [
            f"{indent}from bs4 import BeautifulSoup",
            f"{indent}_soup = BeautifulSoup({html_var}, 'html.parser')",
            f"{indent}_table = _soup.select_one({selector_var} or 'table')",
            f"{indent}{result_var} = []",
            f"{indent}if _table:",
            f"{indent}    for _tr in _table.find_all('tr'):",
            f"{indent}        _cells = _tr.find_all(['td', 'th'])",
            f"{indent}        if _cells:",
            f"{indent}            {result_var}.append([c.get_text(strip=True) for c in _cells])"
        ]
        return "\n".join(code_lines)

