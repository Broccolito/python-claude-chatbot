# Claude Streamlit Chatbot with MCP Tools

A powerful chatbot built with Streamlit that uses Claude API and implements Model Context Protocol (MCP) tools for enhanced capabilities.

## Features

- **Claude Sonnet 4 Integration**: Uses the latest `claude-sonnet-4-20250514` model
- **MCP Tool Support**: Implements multiple tools that Claude can use:
  - **Calculator**: Perform mathematical calculations
  - **Web Search**: Search the web for information (placeholder - integrate with real APIs)
  - **File Reader**: Read and analyze text files
  - **Code Executor**: Execute Python code safely with restrictions
- **Interactive UI**: Clean Streamlit interface with real-time chat
- **Tool Visualization**: View available tools and their schemas in the sidebar

## Installation

1. **Clone or download the files**
   ```bash
   # Save the Python code as app.py and requirements.txt
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Get your Anthropic API key**
   - Visit [Anthropic Console](https://console.anthropic.com/)
   - Create an account and generate an API key
   - Keep your API key secure

## Usage

1. **Run the application**
   ```bash
   streamlit run app.py
   ```

2. **Configure the chatbot**
   - Enter your Anthropic API key in the sidebar
   - Review the available tools in the sidebar

3. **Start chatting**
   - Ask questions that might benefit from tool usage
   - Examples:
     - "Calculate 15% of 2,847"
     - "Execute this Python code: print('Hello World')"
     - "Read the contents of data.txt"
     - "Search for information about climate change"

## MCP Tools Explained

### Calculator
- Safely evaluates mathematical expressions
- Supports basic operations: +, -, *, /, ^, ()
- Security restrictions prevent code injection

### Web Search
- Currently a placeholder implementation
- To activate: integrate with APIs like Google Custom Search, Bing API, or DuckDuckGo
- Returns search results for queries

### File Reader
- Reads text-based files (.txt, .md, .json, .csv, .py)
- Security restrictions limit file types and locations
- Truncates large files for safety

### Code Executor
- Executes Python code in a sandboxed environment
- 10-second timeout for safety
- Runs in temporary directory with restricted permissions

## Security Features

- **API Key Protection**: Masked input field
- **Code Sandboxing**: Restricted execution environment
- **File Access Limits**: Only safe file types and locations
- **Timeout Protection**: Prevents long-running operations
- **Expression Validation**: Safe mathematical evaluation only

## Customization

### Adding New Tools
1. Define the tool in `MCPToolManager.available_tools`
2. Add the execution logic in `MCPToolManager.execute_tool()`
3. Implement the specific tool method (e.g., `_your_tool_name()`)

### Integrating Real Web Search
Replace the `_web_search()` method with real API integration:

```python
def _web_search(self, query: str) -> str:
    # Example with Google Custom Search
    api_key = "your_google_api_key"
    cx = "your_custom_search_engine_id"
    url = f"https://www.googleapis.com/customsearch/v1?key={api_key}&cx={cx}&q={query}"
    
    response = requests.get(url)
    results = response.json()
    
    # Format and return results
    return format_search_results(results)
```

### Modifying Claude Parameters
Adjust the API call parameters in `chat_with_claude()`:
- `max_tokens`: Maximum response length
- `temperature`: Creativity level (0.0-1.0)
- `model`: Claude model version

## Troubleshooting

### Common Issues

1. **API Key Errors**
   - Ensure your Anthropic API key is valid and has sufficient credits
   - Check for typos in the API key

2. **Tool Execution Failures**
   - File permissions issues: ensure the app has read access to files
   - Code execution timeout: reduce complexity or execution time

3. **Streamlit Issues**
   - Clear browser cache if the app doesn't load properly
   - Restart the Streamlit server if changes don't appear

### Error Messages
- "Invalid API key": Check your Anthropic API key
- "Tool execution timeout": Reduce code complexity
- "File not found": Check file path and permissions

## Development

### Project Structure
```
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
└── README.md          # This guide
```

### Key Components
- `MCPToolManager`: Handles all MCP tools and execution
- `chat_with_claude()`: Manages Claude API communication
- `initialize_anthropic_client()`: Sets up API client
- Streamlit UI components for chat interface

## Advanced Usage

### Batch Operations
The chatbot can handle complex multi-step operations:
- "Calculate the area of a circle with radius 5, then write Python code to verify this"
- "Read config.json and calculate the total budget from the data"

### File Analysis
Upload or reference files for analysis:
- "Read sales_data.csv and summarize the key trends"
- "Execute the Python script in analysis.py"

### Mathematical Problem Solving
Use the calculator for complex calculations:
- "Calculate compound interest: $10,000 at 5% annually for 10 years"
- "What's the square root of 12,345?"

## License

This project is open source. Modify and distribute as needed.

## Contributing

Feel free to:
- Add new MCP tools
- Improve security features
- Enhance the UI/UX
- Integrate additional APIs

## Support

For issues related to:
- Anthropic API: Visit [Anthropic Documentation](https://docs.anthropic.com)
- Streamlit: Visit [Streamlit Documentation](https://docs.streamlit.io)
- This implementation: Check the code comments and error messages

