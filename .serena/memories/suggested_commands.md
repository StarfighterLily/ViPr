# Development Commands for ViPr

## Running the Application
```powershell
python main.py     # Run the main ViPr application
```

## Testing
```powershell
python -m pytest tests/                          # Run all tests
python -m pytest tests/test_execution_engine.py  # Test execution engine
python -m pytest tests/test_type_system.py       # Test type system
python -m pytest tests/test_integration.py       # Test integration
```

## Code Style & Linting
```powershell
# Note: No explicit linting/formatting setup found, follow existing conventions
# - Type hints for all functions
# - Docstrings for classes and methods
# - Snake_case for variables, PascalCase for classes
```

## Windows-Specific Notes
- Use `python` or `python.exe` (not `python3`)
- Use backslashes or forward slashes in paths
- Use semicolon (;) to chain commands on one line
