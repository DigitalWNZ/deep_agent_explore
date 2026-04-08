# 🚀 Deep Agent Exploration Workspace

Welcome to the **Deep Agent Exploration** repository. This workspace serves as a comprehensive research and development environment for evaluating, prototyping, and comparing highly autonomous agent architectures—specifically contrasting LangChain/LangGraph patterns against the **Google Agent Development Kit (ADK)** framework.

---

## 📁 Directory & File Guide (Organized by Topic)

### 📘 1. Reference Implementations & Concepts
*   **`deep-agents-langchain-blog/`**
    *   **Function**: The baseline reference project implementing the Agent Skills standard using **LangChain**, **LangGraph**, and **Anthropic**. Features dynamic `SKILL.md` loading, a `write_todos` planning tool, and a dual-pane Streamlit interface.
*   **`Deep_Agents_Blog.ipynb`**
    *   **Function**: A Jupyter Notebook outlining the conceptual architecture and initial theoretical prototypes for dynamic skill orchestration and ReAct prompting loops.

---

### 🛠️ 2. ReAct Prototyping Scripts (Standalone R&D)
*   **`react_from_scratch.py`**
    *   **Function**: A pure Python implementation of the ReAct (Reasoning + Action) framework built entirely from first principles without relying on external agent frameworks.
*   **`react_in_adk.py`**
    *   **Function**: Initial experimental scripts integrating the core ReAct loop pattern directly into the ADK `LlmAgent` ecosystem.
*   **`react_in_adk_full.py`** & **`react_in_adk_full_googlesearch.py`**
    *   **Function**: Advanced ADK ReAct orchestrators featuring complete tool sets, persistent execution cycles, and direct Automatic Function Calling (AFC) wrappers for Google Search capabilities.

---

### 🚀 3. The ADK General-Purpose Deep Agent
*   **`general_purpose_deep_agent/`**
    *   **Function**: The flagship full-stack agent built entirely on ADK.
    *   **Key Features**:
        *   **Dynamic Skills**: Loads specialized capabilities (`research`, `writer`) dynamically using ADK's native `SkillToolset` and `load_skill_from_dir`.
        *   **Real-Time Observability**: Powered by a live-streaming Streamlit dashboard (`adk_app.py`) with split-pane sidebars visualizing current workspace files and active skill profiles.
        *   **Secure Sandbox**: Writes all intermediate notes and drafts exclusively to a localized `workspace/` folder using specific workspace tools to prevent system pollution.

---

## 📝 Core Documents
*   **`tool_list.md`**
    *   **Function**: A reference markdown index tracking the various callable tools and functions registered across the prototype scripts.
*   **`code_agent_analysis.md`**
    *   **Function**: An in-depth markdown analysis report outlining tool conflict resolutions, architecture decisions, and comparison metrics between the reference frameworks and ADK.
