# Code Agent Systems Comparison: Claude Code, Codex, and Gemini CLI

This report details a comprehensive source code analysis of the three CLI-based agentic coding frameworks provided in the `code_agent/` directory: **Claude Code**, **Codex**, and **Gemini CLI**.

---

## 1. Architectural & Operational Comparison

### 1.1 Prompt & Context Management
- **Claude Code**: Implements an advanced dual-mode contextual architecture (`EnterPlanModeTool`, `ExitPlanModeTool`), dynamically splitting reasoning into a separate Planning phase before heavy IO execution. Context management utilizes sophisticated memory snapshots, cost tracking, and dynamic system prompt hydration mapped perfectly to cost budgets.
- **Codex**: Focuses heavily on deterministic execution prompts paired directly with specific loaded skill dependencies (`core-skills`). Uses hard sandboxing and fixed multi-turn instruction templates.
- **Gemini CLI**: Emphasizes continuous context via file reading and tracking (e.g., `trackerTools.ts`, `jit-context.ts`). Relies heavily on planning mode transitions (`enter-plan-mode.ts`) and proactive shell tools.

### 1.2 Toolset Architecture
- **Claude Code**: Extremely rich and specialized toolset (over 40 dedicated tools). Distinguishes itself with dedicated Git Worktree support (`EnterWorktreeTool`, `ExitWorktreeTool`), rich file/notebook editing (`NotebookEditTool`), fine-grained MCP operations, scheduling (`ScheduleCronTool`), and sub-agent delegation.
- **Codex**: Highly secure, sandboxed tool execution. Leverages native Linux/Windows sandboxing and a specialized process-hardening layer for command execution rather than direct unrestricted system calls.
- **Gemini CLI**: Strong file-oriented and MCP tools (e.g., `mcp-client.ts`, `read-many-files.ts`, `web-fetch.ts`, `write-todos.ts`). Includes specific background shell tools and topic tracking.

### 1.3 Sub-agent & Multi-agent Delegation
- **Claude Code**: **Native and fully autonomous sub-agent support.** Uses `AgentTool.ts` and `forkSubagent.ts` to allow the primary agent to fork distinct sub-agent threads, delegate complex independent research tasks with isolated prompts and focused toolsets, and perfectly resume their context once complete.
- **Codex**: Relies on skill loaders and predefined external models (`models-manager`) rather than dynamic sub-agent delegation loops.
- **Gemini CLI**: Supports server-to-server / A2A architectures (`a2a-server`), but lacks the fine-grained dynamic forking of specialized sub-agent threads found in Claude Code.

### 1.4 File Access & IO Operations
- **Claude Code**: Provides semantic and precise file IO tools including `GrepTool`, `GlobTool`, `FileEditTool`, and full LSP integration (`LSPTool`). This allows the agent to surgically inspect symbol dependencies without needing to dump full file contents into the context window.
- **Codex**: Implements strict sandboxed IO policies via its Bazel/Rust execution harness.
- **Gemini CLI**: Features optimized bulk file operations (`read-many-files.ts`) and robust `ripGrep.ts` parsing for broad project context searches.

---

## 2. Why Claude Code Outperforms Codex and Gemini CLI

1. **Advanced Sub-agent Delegation**: Claude Code’s native ability to fork independent sub-agents (`forkSubagent.ts`) allows it to parallelize complex code exploration and testing without polluting the primary context window.
2. **Sophisticated Code & Environment Tooling**: Features like Git Worktree isolation, LSP-powered symbol navigation, and interactive Notebook editing allow Claude Code to interact with codebases safely, semantically, and at a higher level of abstraction than raw text edits.
3. **Dynamic Planning Mode Architecture**: The seamless transition into explicit Planning phases (`EnterPlanModeTool`) enforces rigorous reasoning and verification prior to executing potentially destructive actions, significantly minimizing errors and context drift.
