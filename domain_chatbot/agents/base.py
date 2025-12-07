"""
Base Agent Framework.

Provides a simple agent abstraction that connects to MCP servers
and uses an LLM to reason about tool usage.

The agent discovers tools from the MCP server and uses their descriptions
to understand when and how to use each tool. It does NOT need to be told
which specific tools to use - it reasons about this based on the task.

Usage:
    agent = Agent(
        name="MyAgent",
        instructions="You help users with X task.",
        model="llama3"
    )
    result = agent.run("Do something")
"""
import json
from typing import Any, Dict, List, Optional

import ollama

from domain_chatbot.mcp.client import call_mcp_tool, list_mcp_tools
from domain_chatbot.utils.json_utils import extract_json


class Agent:
    """
    A simple agent that connects to MCP tools and uses an LLM.
    
    The agent:
    1. Discovers available tools from MCP server
    2. Reads tool descriptions to understand their purpose
    3. Reasons about which tools to use for the given task
    4. Executes tools and processes results
    5. Provides a final answer to the user
    """
    
    DEFAULT_MODEL = "llama3"
    MAX_ITERATIONS = 5
    
    def __init__(
        self,
        name: str,
        instructions: str,
        model: str = None,
    ):
        """
        Create an agent.
        
        Args:
            name: Agent name for identification
            instructions: High-level instructions describing what the agent does.
                         Should describe the TASK, not which specific tools to use.
            model: Ollama model to use (default: llama3)
        """
        self.name = name
        self.instructions = instructions
        self.model = model or self.DEFAULT_MODEL
        self._tools_cache: Optional[List[Dict]] = None
    
    def _get_tools(self) -> List[Dict[str, Any]]:
        """Fetch and cache tools from MCP server."""
        if self._tools_cache is None:
            self._tools_cache = list_mcp_tools()
        return self._tools_cache
    
    def _format_tools(self, tools: List[Dict]) -> str:
        """
        Format tools with full descriptions for the system prompt.
        
        Includes tool name, description, parameters with their types and descriptions.
        This gives the LLM enough context to decide which tools to use.
        """
        tool_docs = []
        
        for tool in tools:
            name = tool["name"]
            desc = tool.get("description", "No description")
            params = tool.get("parameters", {})
            required = tool.get("required", [])
            
            # Build parameter documentation
            param_lines = []
            for param_name, param_info in params.items():
                param_type = param_info.get("type", "string")
                param_desc = param_info.get("description", "")
                req_marker = "(required)" if param_name in required else "(optional)"
                param_lines.append(f"    - {param_name} ({param_type}) {req_marker}: {param_desc}")
            
            params_doc = "\n".join(param_lines) if param_lines else "    (no parameters)"
            
            tool_docs.append(f"""### {name}
{desc}

Parameters:
{params_doc}
""")
        
        return "\n".join(tool_docs)
    
    def _build_system_prompt(self, task: str) -> str:
        """Build the system prompt with tools and instructions."""
        tools = self._get_tools()
        tools_text = self._format_tools(tools)
        
        return f"""# Your Role
{self.instructions}

# Current Task
{task}

# Available Tools
Read the tool descriptions carefully to understand what each tool does and when to use it.

{tools_text}

# How to Respond
Always respond with valid JSON in one of these formats:

To call a tool:
{{"action": "call_tool", "tool": "tool_name", "args": {{"param": "value"}}}}

To provide your final answer:
{{"action": "final_answer", "message": "your response to the user"}}

# Important Rules
- Read tool descriptions to understand what each tool does
- Decide which tools are needed based on the task
- Call one tool at a time and wait for the result
- After each result, decide: call another tool OR give final_answer
- You MUST end with final_answer to respond to the user"""
    
    def _validate_tool(self, name: str, args: Dict, tools: List[Dict]) -> Optional[str]:
        """Validate tool call. Returns error message or None if valid."""
        tool_def = next((t for t in tools if t["name"] == name), None)
        if not tool_def:
            available = ", ".join(t["name"] for t in tools)
            return f"Unknown tool: {name}. Available tools: {available}"
        
        for param in tool_def.get("required", []):
            if param not in args:
                return f"Missing required parameter: {param}"
        return None
    
    def run(self, task: str) -> Dict[str, Any]:
        """
        Run the agent on a task.
        
        The agent will:
        1. Read the task and available tool descriptions
        2. Decide which tools to call based on the task
        3. Execute tools and process results
        4. Return final answer
        
        Args:
            task: The task description
            
        Returns:
            Dict with 'steps' (list of tool calls) and 'final_message'
        """
        steps = []
        tools = self._get_tools()
        system_prompt = self._build_system_prompt(task)
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": task}
        ]
        
        for _ in range(self.MAX_ITERATIONS):
            try:
                response = ollama.chat(model=self.model, messages=messages)
                content = response["message"]["content"]
                
                action_data, error = extract_json(content)
                if error:
                    messages.append({"role": "assistant", "content": content})
                    messages.append({"role": "user", "content": f"Error: {error}. Respond with valid JSON."})
                    continue
                
                action = action_data.get("action")
                
                if action == "final_answer":
                    return {
                        "steps": steps,
                        "final_message": action_data.get("message", "")
                    }
                
                if action == "call_tool":
                    tool_name = action_data.get("tool")
                    args = action_data.get("args", {})
                    
                    error = self._validate_tool(tool_name, args, tools)
                    if error:
                        messages.append({"role": "assistant", "content": content})
                        messages.append({"role": "user", "content": f"Error: {error}"})
                        continue
                    
                    steps.append({"tool": tool_name, "args": args})
                    
                    try:
                        result = call_mcp_tool(tool_name, **args)
                        steps[-1]["result"] = result
                        
                        messages.append({"role": "assistant", "content": content})
                        messages.append({
                            "role": "user",
                            "content": f"Tool result: {json.dumps(result)}\n\nBased on this result, decide your next action."
                        })
                    except Exception as e:
                        steps[-1]["error"] = str(e)
                        messages.append({"role": "assistant", "content": content})
                        messages.append({
                            "role": "user",
                            "content": f"Tool error: {e}. Handle this gracefully in your final answer."
                        })
                else:
                    messages.append({"role": "assistant", "content": content})
                    messages.append({"role": "user", "content": "Invalid action. Use 'call_tool' or 'final_answer'."})
                    
            except Exception as e:
                return {
                    "steps": steps,
                    "final_message": f"Error: {e}"
                }
        
        return {
            "steps": steps,
            "final_message": "Could not complete the task within the allowed steps."
        }
