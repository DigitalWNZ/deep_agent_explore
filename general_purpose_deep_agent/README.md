# 🚀 ADK General-Purpose Deep Agent

Welcome to the **ADK General-Purpose Deep Agent** repository. This project demonstrates how to build a highly autonomous, general-purpose AI assistant using the **Google Agent Development Kit (ADK)**. The agent features dynamic skill loading, robust task planning, and a real-time Streamlit web dashboard for full observability.

---

## 📁 Repository Structure & Function Guide

Below is a comprehensive breakdown of every folder and file in this repository, explaining exactly what each component does:

### 📂 Folders

*   **`skills/`**
    *   **Function**: A plug-and-play directory containing modular capabilities that the agent can load dynamically. Each subfolder (e.g., `research`, `writer`) contains a `SKILL.md` file defining clear instructions, rules, and expected behaviors for that specific skill.
*   **`workspace/`**
    *   **Function**: A strict, sandboxed output directory. All research notes, blog drafts, and intermediate agent artifacts are saved here using dedicated workspace tools to prevent any interference with the agent's core instructions or system files.

---

### 📄 Core Files

*   **`adk_general_agent.py`**
    *   **Function**: The primary orchestration engine and agent definition file.
    *   **Key Features**:
        *   Implements tools for memory loading (`adk.tools.load_memory`), task decomposition (`write_todos`), and safe file operations (`workspace_write`, `workspace_read`).
        *   Dynamically discovers and loads local skills using ADK's native `load_skill_from_dir` and `SkillToolset`.
        *   Defines the core ReAct-based prompt instructing the agent to reason explicitly before executing actions.

*   **`adk_app.py`**
    *   **Function**: A real-time, interactive Streamlit web dashboard.
    *   **Key Features**:
        *   Streams the agent's internal thoughts, tool calls, and responses asynchronously via `adk.runners.run_async`.
        *   Displays a live, split-pane sidebar showing active workspace files and loaded skills for complete transparency.

*   **`test_general_agent.py`**
    *   **Function**: A test script used to validate the agent's core capabilities, tool bindings, and reasoning logic without needing to start the full web user interface.

---

## 🚀 Getting Started

### Running the Dashboard
Start the interactive Streamlit interface with:
```bash
streamlit run adk_app.py
```
