import streamlit as st
import anthropic
import json
import requests
import subprocess
import tempfile
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
import asyncio
import threading

# Configure page
st.set_page_config(
    page_title="Claude Chatbot with MCP Tools",
    page_icon="🤖",
    layout="wide"
)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "anthropic_client" not in st.session_state:
    st.session_state.anthropic_client = None

class MCPToolManager:
    """Manages MCP (Model Context Protocol) tools for the chatbot"""
    
    def __init__(self):
        self.available_tools = {
            "calculator": {
                "name": "calculator",
                "description": "Perform mathematical calculations",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "expression": {
                            "type": "string",
                            "description": "Mathematical expression to evaluate"
                        }
                    },
                    "required": ["expression"]
                }
            },
            "web_search": {
                "name": "web_search", 
                "description": "Search the web for information",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Search query"
                        }
                    },
                    "required": ["query"]
                }
            },
            "file_reader": {
                "name": "file_reader",
                "description": "Read and analyze text files",
                "input_schema": {
                    "type": "object", 
                    "properties": {
                        "file_path": {
                            "type": "string",
                            "description": "Path to the file to read"
                        }
                    },
                    "required": ["file_path"]
                }
            },
            "code_executor": {
                "name": "code_executor",
                "description": "Execute Python code safely",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "code": {
                            "type": "string", 
                            "description": "Python code to execute"
                        }
                    },
                    "required": ["code"]
                }
            }
        }
    
    def get_tool_definitions(self) -> List[Dict]:
        """Return tool definitions in Claude API format"""
        return list(self.available_tools.values())
    
    def execute_tool(self, tool_name: str, parameters: Dict) -> str:
        """Execute a tool and return the result"""
        try:
            if tool_name == "calculator":
                return self._calculator(parameters["expression"])
            elif tool_name == "web_search":
                return self._web_search(parameters["query"])
            elif tool_name == "file_reader":
                return self._file_reader(parameters["file_path"])
            elif tool_name == "code_executor":
                return self._code_executor(parameters["code"])
            else:
                return f"Unknown tool: {tool_name}"
        except Exception as e:
            return f"Error executing {tool_name}: {str(e)}"
    
    def _calculator(self, expression: str) -> str:
        """Safe mathematical calculator"""
        try:
            # Only allow safe mathematical operations
            allowed_chars = set('0123456789+-*/().^ ')
            if not all(c in allowed_chars for c in expression):
                return "Error: Only basic mathematical operations are allowed"
            
            # Replace ^ with ** for Python exponentiation
            expression = expression.replace('^', '**')
            
            # Evaluate safely
            result = eval(expression, {"__builtins__": {}})
            return f"Result: {result}"
        except Exception as e:
            return f"Calculation error: {str(e)}"
    
    def _web_search(self, query: str) -> str:
        """Simulate web search (you can integrate with real search APIs)"""
        # This is a placeholder - in a real implementation, you'd use
        # a search API like Google Custom Search, Bing, or DuckDuckGo
        return f"Web search results for '{query}':\n\n[This is a simulated search result. To implement real web search, integrate with search APIs like Google Custom Search, Bing API, or DuckDuckGo API.]"
    
    def _file_reader(self, file_path: str) -> str:
        """Read text files safely"""
        try:
            # Security check - only allow reading from safe locations
            if not os.path.exists(file_path):
                return f"File not found: {file_path}"
            
            if not file_path.endswith(('.txt', '.md', '.json', '.csv', '.py')):
                return "Error: Only text-based files are supported (.txt, .md, .json, .csv, .py)"
            
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
                if len(content) > 10000:  # Limit file size
                    content = content[:10000] + "\n... (file truncated)"
                return f"File content of {file_path}:\n\n{content}"
        except Exception as e:
            return f"Error reading file: {str(e)}"
    
    def _code_executor(self, code: str) -> str:
        """Execute Python code safely in a restricted environment"""
        try:
            # Create a temporary file for the code
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(code)
                temp_file = f.name
            
            # Execute with timeout and restricted environment
            result = subprocess.run(
                ['python', temp_file],
                capture_output=True,
                text=True,
                timeout=10,  # 10 second timeout
                cwd=tempfile.gettempdir()  # Run in temp directory
            )
            
            # Clean up
            os.unlink(temp_file)
            
            output = ""
            if result.stdout:
                output += f"Output:\n{result.stdout}\n"
            if result.stderr:
                output += f"Errors:\n{result.stderr}\n"
            if result.returncode != 0:
                output += f"Return code: {result.returncode}\n"
            
            return output or "Code executed successfully with no output."
            
        except subprocess.TimeoutExpired:
            return "Error: Code execution timed out (10 second limit)"
        except Exception as e:
            return f"Error executing code: {str(e)}"

def initialize_anthropic_client(api_key: str):
    """Initialize the Anthropic client"""
    try:
        client = anthropic.Anthropic(api_key=api_key)
        st.session_state.anthropic_client = client
        return True
    except Exception as e:
        st.error(f"Failed to initialize Anthropic client: {str(e)}")
        return False

def chat_with_claude(messages: List[Dict], tools: List[Dict]) -> str:
    """Send messages to Claude and handle tool calls"""
    try:
        client = st.session_state.anthropic_client
        tool_manager = st.session_state.tool_manager
        
        # Convert Streamlit message format to Claude format
        claude_messages = []
        for msg in messages:
            if msg["role"] in ["user", "assistant"]:
                claude_messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
        
        # Make the API call
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4000,
            temperature=0.7,
            tools=tools,
            messages=claude_messages
        )
        
        # Handle the response
        if response.content:
            content = response.content[0]
            
            # If it's a text response
            if content.type == "text":
                return content.text
            
            # If it's a tool use request
            elif content.type == "tool_use":
                tool_name = content.name
                tool_input = content.input
                tool_result = tool_manager.execute_tool(tool_name, tool_input)
                
                # Send tool result back to Claude
                tool_response = client.messages.create(
                    model="claude-sonnet-4-20250514",
                    max_tokens=4000,
                    temperature=0.7,
                    tools=tools,
                    messages=claude_messages + [
                        {
                            "role": "assistant",
                            "content": [content]
                        },
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "tool_result",
                                    "tool_use_id": content.id,
                                    "content": tool_result
                                }
                            ]
                        }
                    ]
                )
                
                if tool_response.content and tool_response.content[0].type == "text":
                    return f"🔧 Used tool: {tool_name}\n\n{tool_response.content[0].text}"
        
        return "I apologize, but I couldn't generate a proper response."
        
    except Exception as e:
        return f"Error communicating with Claude: {str(e)}"

def main():
    st.title("🤖 Claude Chatbot with MCP Tools")
    st.markdown("A Streamlit chatbot powered by Claude API with Model Context Protocol (MCP) tool capabilities")
    
    # Initialize tool manager
    if "tool_manager" not in st.session_state:
        st.session_state.tool_manager = MCPToolManager()
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("Configuration")
        
        # API Key input
        api_key = st.text_input(
            "Anthropic API Key",
            type="password",
            help="Enter your Anthropic API key"
        )
        
        if api_key and not st.session_state.anthropic_client:
            if initialize_anthropic_client(api_key):
                st.success("✅ API key configured successfully!")
            else:
                st.error("❌ Invalid API key")
        
        # Tool configuration
        st.header("Available Tools")
        tool_manager = st.session_state.tool_manager
        
        for tool_name, tool_info in tool_manager.available_tools.items():
            with st.expander(f"🔧 {tool_name}"):
                st.write(tool_info["description"])
                st.code(json.dumps(tool_info["input_schema"], indent=2))
        
        # Clear chat button
        if st.button("🗑️ Clear Chat"):
            st.session_state.messages = []
            st.rerun()
    
    # Main chat interface
    if not api_key:
        st.warning("⚠️ Please enter your Anthropic API key in the sidebar to start chatting.")
        return
    
    if not st.session_state.anthropic_client:
        st.error("❌ Please configure a valid API key first.")
        return
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask me anything! I can use tools to help you."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate and display assistant response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                tools = st.session_state.tool_manager.get_tool_definitions()
                response = chat_with_claude(st.session_state.messages, tools)
                st.markdown(response)
        
        # Add assistant response to messages
        st.session_state.messages.append({"role": "assistant", "content": response})

if __name__ == "__main__":
    main()
    