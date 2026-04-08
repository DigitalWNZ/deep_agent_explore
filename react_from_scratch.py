import os
os.environ["GOOGLE_CLOUD_PROJECT"] = "cloud-llm-preview1"
os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"
import json
import time
from typing import List, Dict, Any, Callable
from rich.console import Console
from rich.panel import Panel
from google import genai
from google.genai import types

console = Console()

# ─── Simulating tools (Same as in Deep_Agents_Blog.ipynb) ────────────────────

def web_search(query: str) -> str:
    """Search the web for current information on a topic."""
    results_db = {
        "agentic AI 2025": "Key 2025 developments: LangGraph 1.0 released with native streaming. MCP adopted as Linux Foundation standard. DeepAgents SDK launched by LangChain. Multi-agent systems now standard in enterprise. Memory architecture identified as primary bottleneck.",
        "ReAct paper": "ReAct: Synergizing Reasoning and Acting in LMs (Yao et al., 2022). Core insight: interleave chain-of-thought with tool actions. Outperforms chain-of-thought alone on HotpotQA, FEVER, ALFWorld. Foundation for modern agent frameworks.",
        "LangGraph features": "LangGraph features: stateful graph execution, checkpointing (SQLite/PostgreSQL), human-in-the-loop interrupts, time-travel debugging, parallel branch execution, streaming. Recommended for all production agents as of 2025.",
        "memory types agents": "Three long-term memory types: Episodic (past events, stored as vector embeddings), Semantic (facts/knowledge, stored in knowledge graphs + RAG), Procedural (skills/workflows, stored in system prompts + fine-tuned weights). Short-term: context window managed by checkpointer.",
        "multi-agent patterns": "Five orchestration patterns: Sequential (pipeline), Parallel (fan-out/fan-in), Hierarchical/Supervisor (hub-and-spoke), Group Chat (AutoGen-style), Magentic (dynamic task-ledger). Pattern choice depends on task independence and need for human oversight.",
    }

    query_lower = query.lower()
    for key, val in results_db.items():
        if any(word in query_lower for word in key.split()):
            return f"[Search: '{query}']\n{val}"

    return f"[Search: '{query}']\nRecent results: Agentic AI systems combining LLMs with tools, memory, and planning are rapidly becoming the standard for complex automation tasks in 2025-2026."


def calculate(expression: str) -> str:
    """Evaluate a mathematical expression."""
    try:
        allowed = {k: v for k, v in __builtins__.items()
                   if k in ('abs', 'round', 'min', 'max', 'sum', 'len')}
        result = eval(expression, {"__builtins__": allowed})
        return f"Result: {expression} = {result}"
    except Exception as e:
        return f"Error evaluating '{expression}': {e}"


def write_file(filename: str, content: str) -> str:
    """Write content to a file in the virtual workspace."""
    print(f" [File written: {filename} ({len(content)} chars)]")
    return f"Successfully wrote {len(content)} characters to '{filename}'"


def read_file(filename: str) -> str:
    """Read a file from the virtual workspace."""
    return f"[Contents of {filename}]: This would contain the previously written content."


tools_list = [web_search, calculate, write_file, read_file]
tool_map: Dict[str, Callable] = {t.__name__: t for t in tools_list}

# ─── Pure Python ReAct Agent ──────────────────────────────────────────────────

class ReActAgent:
    def __init__(self, model_name: str = "gemini-3-flash-preview", max_steps: int = 10):
        self.client = genai.Client(vertexai=True, project="cloud-llm-preview1")
        self.model_name = model_name
        self.max_steps = max_steps
        self.system_instruction = """You are a precise research agent. Use tools to find accurate, current information.
For any research task:
1. ALWAYS search for current information before answering
2. Use multiple searches to build a complete picture
3. Think step by step — don't rush to conclusions

When you have enough information, synthesize a comprehensive, well-structured answer."""

    def print_trace(self, messages: List[Dict[str, Any]], title: str = "Agent Execution Trace"):
        """Print a nicely formatted agent reasoning trace."""
        console.print(f"\n[bold blue]{'='*60}[/bold blue]")
        console.print(f"[bold white]{title}[/bold white]")
        console.print(f"[bold blue]{'='*60}[/bold blue]\n")

        for msg in messages:
            role = msg["role"]
            if role == "user":
                console.print(Panel(
                    msg["content"],
                    title="[green]👤 User[/green]",
                    border_style="green"
                ))
            elif role == "model":
                if msg.get("content"):
                    console.print(Panel(
                        msg["content"],
                        title="[blue]🤖 Agent[/blue]",
                        border_style="blue"
                    ))
                if msg.get("tool_calls"):
                    for tc in msg["tool_calls"]:
                        args_str = json.dumps(tc.get("args", {}), indent=2)
                        console.print(Panel(
                            f"[yellow]Tool:[/yellow] {tc['name']}\n[yellow]Args:[/yellow]\n{args_str}",
                            title="[yellow]🔧 Tool Call[/yellow]",
                            border_style="yellow"
                        ))
            elif role == "tool":
                content = str(msg["content"])
                if len(content) > 400:
                    content = content[:400] + "\n... [truncated]"
                console.print(Panel(
                    content,
                    title="[magenta]📊 Tool Result[/magenta]",
                    border_style="magenta"
                ))

        console.print(f"\n[dim]Total messages in trace: {len(messages)}[/dim]\n")

    def run(self, prompt: str) -> str:
        """Executes the ReAct loop from scratch using pure Python and Gemini."""
        if not self.client:
            raise ValueError("Gemini Vertex AI client could not be initialized.")

        console.print("\n[bold cyan]Running Pure Python ReAct agent from scratch...[/bold cyan]\n")
        
        # Standardize conversation history for Gemini API and trace printing
        contents = []
        trace_messages = [{"role": "user", "content": prompt}]
        
        # Initial User message for Gemini
        contents.append(types.Content(
            role="user",
            parts=[types.Part.from_text(text=prompt)]
        ))

        for step in range(self.max_steps):
            console.print(f"[dim]Reasoning step {step + 1}...[/dim]")

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=contents,
                config=types.GenerateContentConfig(
                    tools=tools_list,
                    system_instruction=self.system_instruction,
                    temperature=0.0
                )
            )

            # Process model response
            text_content = response.text if response.text else ""
            function_calls = response.function_calls

            # Trace message for the model output
            trace_msg = {
                "role": "model",
                "content": text_content,
                "tool_calls": []
            }

            part_list = []
            if text_content:
                part_list.append(types.Part.from_text(text=text_content))

            if function_calls:
                for fc in function_calls:
                    args_dict = dict(fc.args) if fc.args else {}
                    trace_msg["tool_calls"].append({
                        "name": fc.name,
                        "args": args_dict
                    })
                    # Create a FunctionCall part manually
                    part_list.append(types.Part.from_function_call(
                        name=fc.name,
                        args=args_dict
                    ))
            
            trace_messages.append(trace_msg)
            contents.append(types.Content(role="model", parts=part_list))

            # If no function calls, the agent has reached the final answer
            if not function_calls:
                console.print(f"[dim]Task complete after {step + 1} reasoning steps[/dim]")
                self.print_trace(trace_messages, "Pure Python ReAct Agent — From Scratch")
                return text_content

            # Execute tool calls and add results as 'tool' role contents
            tool_parts = []
            for fc in function_calls:
                tool_name = fc.name
                tool_args = dict(fc.args) if fc.args else {}
                
                console.print(f"[dim]Calling tool: {tool_name}({list(tool_args.keys())})[/dim]")
                
                if tool_name in tool_map:
                    try:
                        result = tool_map[tool_name](**tool_args)
                    except Exception as e:
                        result = f"Error executing {tool_name}: {e}"
                else:
                    result = f"Error: tool '{tool_name}' not found"

                trace_messages.append({
                    "role": "tool",
                    "content": result,
                    "name": tool_name
                })

                tool_parts.append(types.Part.from_function_response(
                    name=tool_name,
                    response={"result": result}
                ))

            contents.append(types.Content(role="user", parts=tool_parts))

        console.print(f"[yellow]Max steps ({self.max_steps}) reached — stopping[/yellow]")
        self.print_trace(trace_messages, "Pure Python ReAct Agent — Max Steps Reached")
        return "Max steps reached without a final answer."


# ─── Example Execution ────────────────────────────────────────────────────────

if __name__ == "__main__":
    agent = ReActAgent(model_name="gemini-3-flash-preview", max_steps=8)
    task = "What is LangGraph and why is it recommended for production AI agents in 2025? Search for the answer and be specific."
    final_answer = agent.run(task)
    
    console.print(Panel(
        final_answer,
        title="Final Answer",
        border_style="cyan"
    ))
