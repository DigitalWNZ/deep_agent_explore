import os
os.environ["GOOGLE_CLOUD_PROJECT"] = "cloud-llm-preview1"
os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"
os.environ["GEMINI_API_KEY"] = "dummy_key"
from google import genai
from google.genai import types
from google import adk
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

# ─── 1. Core Tools ────────────────────────────────────────────────────────────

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


# ─── 2. Planning & Task Tracking Tools ────────────────────────────────────────

tasks_db = {}

def write_todos(todos: list[str]) -> str:
    """Create a list of tasks to track progress on a complex objective."""
    global tasks_db
    tasks_db.clear()
    for i, task_desc in enumerate(todos):
        tasks_db[f"task_{i+1}"] = {"description": task_desc, "status": "pending"}
    return f"Planned {len(todos)} tasks successfully."


def update_task(task_id: str, status: str) -> str:
    """Update the status of a specific task (e.g., 'in_progress', 'done')."""
    if task_id in tasks_db:
        tasks_db[task_id]["status"] = status
        return f"Task '{task_id}' updated to '{status}'."
    return f"Error: task '{task_id}' not found."


def get_task_plan() -> str:
    """Get the current plan and the status of all tasks."""
    if not tasks_db:
        return "No tasks currently planned."
    plan_str = "Current Plan:\n"
    for tid, info in tasks_db.items():
        plan_str += f"[{tid}] {info['description']} - {info['status']}\n"
    return plan_str


# ─── 3. Memory Tools ──────────────────────────────────────────────────────────

# Leveraging ADK's built-in Memory Service instead of building manually.
# The agent uses adk.tools.load_memory to recall memory context for the user.

all_tools = [web_search, calculate, write_file, read_file, write_todos, update_task, get_task_plan, adk.tools.load_memory]

# ─── ADK Full Deep Agent ──────────────────────────────────────────────────────

FULL_DEEP_AGENT_PROMPT = """You are a Deep Agent — a sophisticated AI system that combines
planning, memory, tool use, and structured reasoning to complete complex tasks.

CORE PRINCIPLES:
1. RECALL FIRST: Always use load_memory at the start to surface any relevant prior context.
2. PLAN ALWAYS: Use write_todos to decompose complex tasks before starting.
3. REASON EXPLICITLY: Explain your thinking before each tool call.
4. TRACK PROGRESS: Update task status as you work through your plan.
5. VERIFY BEFORE CONCLUDING: Check all tasks are done before writing final answer.

MEMORY DISCIPLINE:
- Use load_memory before starting any research to avoid redundant work.
- Treat loaded memories as your baseline context and knowledge base.

QUALITY STANDARDS:
- Be specific and cite your sources (even simulated ones)
- Acknowledge uncertainty when you encounter it
- Write lengthy outputs to files rather than cramming into the response
- Prefer depth over breadth for technical topics"""

agent = adk.agents.LlmAgent(
    name="FullDeepAgent",
    model="gemini-3-flash-preview",
    instruction=FULL_DEEP_AGENT_PROMPT,
    tools=all_tools
)


# ─── Example Execution ────────────────────────────────────────────────────────

if __name__ == "__main__":
    console.print("\n[bold red]🚀 Running ADK Full Deep Agent...[/bold red]\n")

    task = """I need a comprehensive technical briefing on building production-grade
Deep Agent systems in 2025. Please:

1. Research the key architectural components of Deep Agents
2. Explain how the ReAct reasoning loop works and why it matters
3. Compare the top frameworks (LangGraph, DeepAgents, AutoGen, CrewAI)
4. Outline the three memory layers and their implementation strategies
5. Summarize best practices for production deployment

This is for experienced AI practitioners — don't oversimplify.
Please plan your approach before starting, track your progress, and remember
the key findings for future reference."""

    console.print(Panel(
        task,
        title="[green]👤 User[/green]",
        border_style="green"
    ))

    runner = adk.Runner(
        app_name="deep_agents_demo",
        agent=agent,
        session_service=adk.sessions.InMemorySessionService(),
        memory_service=adk.memory.InMemoryMemoryService(),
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
