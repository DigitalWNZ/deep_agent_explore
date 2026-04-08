import os
os.environ["GOOGLE_CLOUD_PROJECT"]="cloud-llm-preview1"
os.environ["GOOGLE_CLOUD_LOCATION"]="global"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"]="True"
from google import genai
from google.genai import types
from google import adk
from rich.console import Console
from rich.panel import Panel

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


# ─── ADK ReAct Agent ──────────────────────────────────────────────────────────

agent = adk.agents.LlmAgent(
    name="ReActAgent",
    model="gemini-3-flash-preview",
    instruction="""You are a precise research agent. Use tools to find accurate, current information.
For any research task:
1. ALWAYS search for current information before answering
2. Use multiple searches to build a complete picture
3. Think step by step — don't rush to conclusions

When you have enough information, synthesize a comprehensive, well-structured answer.""",
    tools=[web_search, calculate, write_file, read_file]
)


# ─── Example Execution ────────────────────────────────────────────────────────

if __name__ == "__main__":
    console.print("\n[bold cyan]Running ADK ReAct Agent...[/bold cyan]\n")

    task = "What is LangGraph and why is it recommended for production AI agents in 2025? Search for the answer and be specific."
    console.print(Panel(
        task,
        title="[green]👤 User[/green]",
        border_style="green"
    ))


    # Ensure the environment is correctly configured for Gemini on Vertex AI
    # In ADK, credentials and projects are normally loaded from the standard ADC environment.
    runner = adk.Runner(
        app_name="deep_agents_demo",
        agent=agent,
        session_service=adk.sessions.InMemorySessionService(),
        auto_create_session=True
    )

    new_msg = types.Content(
        role="user",
        parts=[types.Part.from_text(text=task)]
    )

    async def main():
        final_answer = ""
        async for event in runner.run_async(user_id="user-1", session_id="session-1", new_message=new_msg):
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        console.print(f"[blue]🤖 Agent/Model:[/blue] {part.text}")
                        final_answer += part.text
                    if part.function_call:
                        console.print(f"[yellow]🔧 Tool Call:[/yellow] {part.function_call.name}({dict(part.function_call.args)})")
                    if part.function_response:
                        console.print(f"[magenta]📊 Tool Result:[/magenta] {part.function_response.response}")

        console.print(Panel(
            final_answer,
            title="Final Answer",
            border_style="cyan"
        ))

    import asyncio
    asyncio.run(main())
