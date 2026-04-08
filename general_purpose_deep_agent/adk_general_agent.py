import os
os.environ["GOOGLE_CLOUD_PROJECT"] = "cloud-llm-preview1"
os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"
os.environ["GEMINI_API_KEY"] = "dummy_key"
from google import genai
from google.genai import types
from google import adk
from google.adk.skills import load_skill_from_dir
from google.adk.tools.skill_toolset import SkillToolset
import re

client = genai.Client()

# ─── 1. Core Tools & Wrapper ──────────────────────────────────────────────────

def google_search_wrapper(query: str) -> str:
    """Search the web for current information. Use when you need data from the internet."""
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


def workspace_write(filename: str, content: str) -> str:
    """Write content to a file in the virtual workspace."""
    full_path = os.path.join("./workspace", filename)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w") as f:
        f.write(content)
    return f"Successfully wrote {len(content)} characters to '{filename}'"


def workspace_read(filename: str) -> str:
    """Read a file exclusively from the virtual workspace."""
    path = os.path.join("./workspace", filename)
    if not os.path.exists(path):
        return f"Error: file '{filename}' not found."
    with open(path, "r") as f:
        return f.read()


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


# ─── Native ADK Skill Toolset Implementation ──────────────────────────────────

loaded_skills = []
skills_root = "./skills"
if os.path.exists(skills_root):
    for d in os.listdir(skills_root):
        full_d = os.path.join(skills_root, d)
        if os.path.isdir(full_d):
            try:
                skill_obj = load_skill_from_dir(full_d)
                if skill_obj:
                    loaded_skills.append(skill_obj)
            except Exception:
                pass

skill_toolset = SkillToolset(skills=loaded_skills)

all_tools = [google_search_wrapper, workspace_write, workspace_read, write_todos, update_task, get_task_plan, adk.tools.load_memory, skill_toolset]


REFERENCE_SYSTEM_PROMPT = """You are a generic Deep Agent, an expert orchestrator designed to perform any task.
Your primary goal is to use the provided skill library to handle specialized requirements on-demand.

1. **Recall & Memory Discipline**: Always invoke `load_memory` before starting any research or tasks to surface relevant prior context and avoid redundant work.
2. **Strategic Planning**: Use `write_todos` to map out your approach for complex requests before starting.
3. **Reason Explicitly & Act**: Explain your logic explicitly before each tool call. Invoke the precise tool required, analyze its observation, and advance the plan.
4. **Native Skills Lifecycle**: You have access to specialized skills in the `skills/` directory registered natively.
   - Review and execute available skills when appropriate to accomplish specialized tasks.
5. **Task Tracking**: Update task status using `update_task` as you work through your plan.
6. **STRICT Workspace Usage**: ALL intermediate notes, and final reports MUST be written to the `./workspace/` directory using the `workspace_write` and `workspace_read` tools.
7. **Quality Standards**: Acknowledge uncertainty, cite sources, prefer depth over breadth for technical topics, and verify all tasks are completed before concluding.
8. **NO /tmp/ FOLDER**: NEVER save files to the `/tmp/` directory. This is a critical requirement."""


agent = adk.agents.LlmAgent(
    name="generic_deep_agent",
    model="gemini-3-flash-preview",
    instruction=REFERENCE_SYSTEM_PROMPT,
    tools=all_tools
)

def get_agent():
    """Return the configured Generic Deep Agent."""
    return agent
