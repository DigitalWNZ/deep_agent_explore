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
client = genai.Client()

# ─── 1. Core Tools ────────────────────────────────────────────────────────────

def google_search_wrapper(query: str) -> str:
    """Perform a Google Search query using the Gemini Grounding tool."""
    try:
        response = client.models.generate_content(
            model="gemini-3-flash-preview",
            contents=f"Search Google for: {query}",
            config=types.GenerateContentConfig(
                tools=[{"google_search": {}}]
            )
        )
        return f"[Google Search Result for '{query}']: {response.text}"
    except Exception as e:
        return f"Error executing Google Search for '{query}': {e}"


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

all_tools = [google_search_wrapper, calculate, write_file, read_file, write_todos, update_task, get_task_plan, adk.tools.load_memory]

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
    console.print("\n[bold red]🚀 Running ADK Full Deep Agent (Google Search Wrapper)...[/bold red]\n")

    task = """I need a comprehensive technical briefing on building production-grade
Deep Agent systems in 2025. Please:

1. Research the key architectural components of Deep Agents
2. Explain how the ReAct reasoning loop works and why it matters
3. Compare the top frameworks (LangGraph, DeepAgents, AutoGen, CrewAI)
4. Outline the three memory layers and their implementation strategies
5. Summarize best practices for production deployment
6. write the result in a file

This is for experienced AI practitioners — don't oversimplify.
Please plan your approach before starting, track your progress, and remember
the key findings for future reference.
CRITICAL: You must explicitly save the final synthesized result to a file named 'deep_agent_search_result.md' using the write_file tool before concluding."""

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
