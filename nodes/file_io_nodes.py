"""
File & I/O Operations Nodes for ViPr

Provides nodes for file system operations and data format conversions:
- File Read/Write operations
- Directory operations
- File metadata operations
- JSON/CSV parsing and generation
"""

import os
import json
import csv
from io import StringIO
from nodes.base import Node
from type_system.value_types import (
    StringType, IntType, FloatType, BoolType, ArrayType, 
    DictType, AnyType, TypedValue, ErrorType
)


class FileReadNode(Node):
    """Read text file contents and return as string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 80, title="File Read")
        self.add_input("filepath", [StringType()])
        self.add_output("content", [StringType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, filepath = self.get_inputs_safely(0, defaults=[""])
        if error or not filepath:
            self.set_output_safely("content", 
                {"message": "Invalid filepath"}, ErrorType())
            self.display_value = "Error: Invalid filepath"
            return
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            self.set_output_safely("content", content, StringType())
            self.display_value = f"Read {len(content)} chars"
        except FileNotFoundError:
            self.set_output_safely("content",
                {"message": f"File not found: {filepath}"}, ErrorType())
            self.display_value = "Error: File not found"
        except Exception as e:
            self.set_output_safely("content",
                {"message": str(e)}, ErrorType())
            self.display_value = f"Error: {str(e)}"
    
    def generate_code(self):
        var_name = self.get_code_variable_name()
        filepath_var = self._get_upstream_var_name(0)
        return f"{var_name} = open({filepath_var}, 'r', encoding='utf-8').read()"


class FileExistsNode(Node):
    """Check if a file exists"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 80, title="File Exists")
        self.add_input("filepath", [StringType()])
        self.add_output("exists", [BoolType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, filepath = self.get_inputs_safely(0, defaults=[""])
        if error or not filepath:
            self.set_output_safely("exists", False, BoolType())
            self.display_value = "False"
            return
        
        exists = os.path.isfile(filepath)
        self.set_output_safely("exists", exists, BoolType())
        self.display_value = str(exists)
    
    def generate_code(self):
        var_name = self.get_code_variable_name()
        filepath_var = self._get_upstream_var_name(0)
        return f"{var_name} = os.path.isfile({filepath_var})"


class DirectoryListNode(Node):
    """List files in a directory"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="Directory List")
        self.add_input("dirpath", [StringType()])
        self.add_output("files", [ArrayType(StringType())])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, dirpath = self.get_inputs_safely(0, defaults=[""])
        if error or not dirpath:
            self.set_output_safely("files", 
                {"message": "Invalid directory path"}, ErrorType())
            self.display_value = "Error"
            return
        
        try:
            files = os.listdir(dirpath)
            self.set_output_safely("files", files, ArrayType(StringType()))
            self.display_value = f"{len(files)} files"
        except FileNotFoundError:
            self.set_output_safely("files",
                {"message": f"Directory not found: {dirpath}"}, ErrorType())
            self.display_value = "Error: Dir not found"
        except Exception as e:
            self.set_output_safely("files",
                {"message": str(e)}, ErrorType())
            self.display_value = f"Error: {str(e)}"
    
    def generate_code(self):
        var_name = self.get_code_variable_name()
        dirpath_var = self._get_upstream_var_name(0)
        return f"{var_name} = os.listdir({dirpath_var})"


class FileSizeNode(Node):
    """Get file size in bytes"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 80, title="File Size")
        self.add_input("filepath", [StringType()])
        self.add_output("size", [IntType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, filepath = self.get_inputs_safely(0, defaults=[""])
        if error or not filepath:
            self.set_output_safely("size",
                {"message": "Invalid filepath"}, ErrorType())
            self.display_value = "Error"
            return
        
        try:
            size = os.path.getsize(filepath)
            self.set_output_safely("size", size, IntType())
            self.display_value = f"{size} bytes"
        except FileNotFoundError:
            self.set_output_safely("size",
                {"message": f"File not found: {filepath}"}, ErrorType())
            self.display_value = "Error: Not found"
        except Exception as e:
            self.set_output_safely("size",
                {"message": str(e)}, ErrorType())
            self.display_value = f"Error: {str(e)}"
    
    def generate_code(self):
        var_name = self.get_code_variable_name()
        filepath_var = self._get_upstream_var_name(0)
        return f"{var_name} = os.path.getsize({filepath_var})"


class DeleteFileNode(Node):
    """Delete a file"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 80, title="Delete File")
        self.add_input("filepath", [StringType()])
        self.add_output("success", [BoolType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, filepath = self.get_inputs_safely(0, defaults=[""])
        if error or not filepath:
            self.set_output_safely("success", False, BoolType())
            self.display_value = "False"
            return
        
        try:
            os.remove(filepath)
            self.set_output_safely("success", True, BoolType())
            self.display_value = "Deleted"
        except FileNotFoundError:
            self.set_output_safely("success", False, BoolType())
            self.display_value = "Not found"
        except Exception as e:
            self.set_output_safely("success", False, BoolType())
            self.display_value = f"Error: {str(e)}"
    
    def generate_code(self):
        var_name = self.get_code_variable_name()
        filepath_var = self._get_upstream_var_name(0)
        return f"{var_name} = (os.remove({filepath_var}) or True)"


class RenameFileNode(Node):
    """Rename or move a file"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="Rename File")
        self.add_input("old_path", [StringType()])
        self.add_input("new_path", [StringType()])
        self.add_output("success", [BoolType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, old_path, new_path = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error or not old_path or not new_path:
            self.set_output_safely("success", False, BoolType())
            self.display_value = "False"
            return
        
        try:
            os.rename(old_path, new_path)
            self.set_output_safely("success", True, BoolType())
            self.display_value = "Renamed"
        except Exception as e:
            self.set_output_safely("success", False, BoolType())
            self.display_value = f"Error: {str(e)}"
    
    def generate_code(self):
        var_name = self.get_code_variable_name()
        old_var = self._get_upstream_var_name(0)
        new_var = self._get_upstream_var_name(1)
        return f"{var_name} = (os.rename({old_var}, {new_var}) or True)"


class CreateDirectoryNode(Node):
    """Create a new directory"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 80, title="Create Directory")
        self.add_input("dirpath", [StringType()])
        self.add_output("success", [BoolType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, dirpath = self.get_inputs_safely(0, defaults=[""])
        if error or not dirpath:
            self.set_output_safely("success", False, BoolType())
            self.display_value = "False"
            return
        
        try:
            os.makedirs(dirpath, exist_ok=True)
            self.set_output_safely("success", True, BoolType())
            self.display_value = "Created"
        except Exception as e:
            self.set_output_safely("success", False, BoolType())
            self.display_value = f"Error: {str(e)}"
    
    def generate_code(self):
        var_name = self.get_code_variable_name()
        dirpath_var = self._get_upstream_var_name(0)
        return f"{var_name} = (os.makedirs({dirpath_var}, exist_ok=True) or True)"


class CopyFileNode(Node):
    """Copy a file"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="Copy File")
        self.add_input("source", [StringType()])
        self.add_input("destination", [StringType()])
        self.add_output("success", [BoolType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, source, destination = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error or not source or not destination:
            self.set_output_safely("success", False, BoolType())
            self.display_value = "False"
            return
        
        try:
            import shutil
            shutil.copy2(source, destination)
            self.set_output_safely("success", True, BoolType())
            self.display_value = "Copied"
        except Exception as e:
            self.set_output_safely("success", False, BoolType())
            self.display_value = f"Error: {str(e)}"
    
    def generate_code(self):
        var_name = self.get_code_variable_name()
        source_var = self._get_upstream_var_name(0)
        dest_var = self._get_upstream_var_name(1)
        return f"{var_name} = (shutil.copy2({source_var}, {dest_var}) or True)"


class JSONParseNode(Node):
    """Parse JSON string to Python object"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="JSON Parse")
        self.add_input("json_str", [StringType()])
        self.add_output("object", [AnyType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, json_str = self.get_inputs_safely(0, defaults=[""])
        if error or not json_str:
            self.set_output_safely("object",
                {"message": "Invalid JSON string"}, ErrorType())
            self.display_value = "Error"
            return
        
        try:
            obj = json.loads(json_str)
            self.set_output_safely("object", obj, AnyType())
            self.display_value = "Parsed"
        except json.JSONDecodeError as e:
            self.set_output_safely("object",
                {"message": f"JSON parse error: {str(e)}"}, ErrorType())
            self.display_value = "Parse error"
        except Exception as e:
            self.set_output_safely("object",
                {"message": str(e)}, ErrorType())
            self.display_value = f"Error: {str(e)}"
    
    def generate_code(self):
        var_name = self.get_code_variable_name()
        json_var = self._get_upstream_var_name(0)
        return f"{var_name} = json.loads({json_var})"


class JSONStringifyNode(Node):
    """Convert Python object to JSON string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="JSON Stringify")
        self.add_input("object", [AnyType()])
        self.add_output("json_str", [StringType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, obj = self.get_inputs_safely(0, defaults=[None])
        if error or obj is None:
            self.set_output_safely("json_str",
                {"message": "Invalid input"}, ErrorType())
            self.display_value = "Error"
            return
        
        try:
            json_str = json.dumps(obj, indent=2)
            self.set_output_safely("json_str", json_str, StringType())
            self.display_value = "Stringified"
        except (TypeError, ValueError) as e:
            self.set_output_safely("json_str",
                {"message": f"Not JSON serializable: {str(e)}"}, ErrorType())
            self.display_value = "Error"
        except Exception as e:
            self.set_output_safely("json_str",
                {"message": str(e)}, ErrorType())
            self.display_value = f"Error: {str(e)}"
    
    def generate_code(self):
        var_name = self.get_code_variable_name()
        obj_var = self._get_upstream_var_name(0)
        return f"{var_name} = json.dumps({obj_var}, indent=2)"


class CSVReadNode(Node):
    """Parse CSV string to array of records (dicts)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="CSV Read")
        self.add_input("csv_str", [StringType()])
        self.add_output("records", [ArrayType(DictType(StringType(), StringType()))])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, csv_str = self.get_inputs_safely(0, defaults=[""])
        if error or not csv_str:
            self.set_output_safely("records",
                {"message": "Invalid CSV string"}, ErrorType())
            self.display_value = "Error"
            return
        
        try:
            f = StringIO(csv_str)
            reader = csv.DictReader(f)
            records = list(reader)
            self.set_output_safely("records", records, ArrayType(DictType(StringType(), StringType())))
            self.display_value = f"{len(records)} records"
        except Exception as e:
            self.set_output_safely("records",
                {"message": str(e)}, ErrorType())
            self.display_value = f"Error: {str(e)}"
    
    def generate_code(self):
        var_name = self.get_code_variable_name()
        csv_var = self._get_upstream_var_name(0)
        return f"""{var_name} = list(csv.DictReader(StringIO({csv_var})))"""


class CSVWriteNode(Node):
    """Convert array of records to CSV string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="CSV Write")
        self.add_input("records", [ArrayType(DictType(StringType(), AnyType()))])
        self.add_output("csv_str", [StringType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, records = self.get_inputs_safely(0, defaults=[[]])
        if error or not isinstance(records, list):
            self.set_output_safely("csv_str",
                {"message": "Invalid records array"}, ErrorType())
            self.display_value = "Error"
            return
        
        try:
            if not records:
                csv_str = ""
            else:
                f = StringIO()
                fieldnames = list(records[0].keys()) if isinstance(records[0], dict) else []
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(records)
                csv_str = f.getvalue()
            
            self.set_output_safely("csv_str", csv_str, StringType())
            self.display_value = "Written"
        except Exception as e:
            self.set_output_safely("csv_str",
                {"message": str(e)}, ErrorType())
            self.display_value = f"Error: {str(e)}"
    
    def generate_code(self):
        var_name = self.get_code_variable_name()
        records_var = self._get_upstream_var_name(0)
        return f"""{var_name} = (lambda records: StringIO(
    ''.join(csv.DictWriter(StringIO(), fieldnames=list(records[0].keys())).writerow(r) or csv.DictWriter(StringIO(), fieldnames=list(records[0].keys())).writerow(r) for r in records) if records else ''
)({records_var})"""
