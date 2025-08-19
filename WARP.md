# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Common Development Commands

### Running the Application
```bash
# Run the Streamlit app directly
streamlit run app.py

# Or use the launcher script for better port management
python launcher.py

# Run with uv package manager
uv run streamlit run app.py
```

### Package Management
```bash
# Install dependencies
uv sync

# Install with optional dependencies for enhanced features
uv sync --extra dev
uv sync --extra web-search
uv sync --extra enhanced-tools

# Add new dependencies
uv add package-name

# Remove dependencies
uv remove package-name
```

### Development Tools
```bash
# Format code
uv run black .

# Lint code
uv run flake8 .

# Type checking
uv run mypy .

# Run all development checks
uv run black . && uv run flake8 . && uv run mypy .
```

### Building Executable
```bash
# Create standalone executable using PyInstaller
uv run pyinstaller "Claude Chatbot.spec"

# The executable will be created in dist/ directory
```

### Git Synchronization
```bash
# Quick sync with remote (automated scripts available)
./auto_sync.sh    # On Unix/macOS
auto_sync.bat     # On Windows
```

## Code Architecture

### Main Application (`app.py`)
The core Streamlit application with two main architectural components:

1. **MCPToolManager Class**: Handles all Model Context Protocol (MCP) tools
   - Manages tool definitions and schemas
   - Executes tools safely with security restrictions
   - Supports: calculator, web_search, file_reader, code_executor

2. **Claude Integration**: Handles communication with Anthropic's Claude API
   - Manages message formatting between Streamlit and Claude formats
   - Handles tool calling workflow and responses
   - Implements proper error handling and timeouts

### Tool System Architecture
The MCP tool system is designed with security and extensibility in mind:

- **Tool Registration**: Tools are defined with JSON schemas in `MCPToolManager.available_tools`
- **Safe Execution**: Each tool has security restrictions (file type limits, timeouts, sandboxing)
- **Modular Design**: New tools can be added by extending the `available_tools` dict and adding execution methods

### Security Layer
Multiple security measures are implemented:
- API key masking in UI
- File access restrictions (specific extensions only)
- Code execution sandboxing with timeouts
- Mathematical expression validation
- Temporary file cleanup

## Key Files and Their Purposes

- `app.py`: Main Streamlit application with MCP tool integration
- `launcher.py`: Cross-platform launcher with port management and browser opening
- `pyproject.toml`: Project configuration with optional dependency groups
- `Claude Chatbot.spec`: PyInstaller specification for creating executables
- `auto_sync.sh/bat`: Automated git synchronization scripts

## Development Notes

### Adding New MCP Tools
1. Add tool definition to `MCPToolManager.available_tools` with proper JSON schema
2. Implement the execution method (e.g., `_your_tool_name()`) in the `MCPToolManager` class
3. Add the tool call in `execute_tool()` method
4. Follow existing security patterns (timeouts, input validation, safe execution)

### Claude API Integration
- Uses `claude-sonnet-4-20250514` model by default
- Implements proper tool calling workflow with result feedback
- Handles both text responses and tool use requests
- Message format conversion between Streamlit and Claude APIs

### UI Components
- Streamlit-based with sidebar configuration
- Tool visualization with expandable schemas
- Real-time chat interface with message history
- API key management with secure input masking

### Package Management Strategy
The project uses `uv` for fast, reliable dependency management:
- Main dependencies: streamlit, anthropic, requests
- Optional groups: dev tools, web search APIs, enhanced data tools
- Lock file ensures reproducible builds across environments

### Cross-Platform Support
- Launcher script detects and works with different Python environments
- Port conflict detection and browser auto-opening
- Signal handling for clean shutdown
- Windows batch and Unix shell scripts for automation
