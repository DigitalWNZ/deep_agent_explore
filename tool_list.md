# Code Agent Systems: Comparative Tool Mapping

| Functional Category | Claude Code | Codex | Gemini CLI |
| :--- | :--- | :--- | :--- |
| **File Reading / Listing** | `FileReadTool`, `GlobTool`, `GrepTool`, `LSPTool` | `loader` | `read-file`, `read-many-files`, `glob`, `grep`, `ripGrep`, `ls` |
| **File Editing / IO** | `FileEditTool`, `FileWriteTool`, `NotebookEditTool` | `render` | `edit`, `write-file`, `diff-utils`, `diffOptions` |
| **Shell & Execution** | `BashTool`, `PowerShellTool` | `system` | `shell`, `shellBackgroundTools` |
| **Web & External Search** | `WebFetchTool`, `WebSearchTool` | `remote` | `web-fetch`, `web-search`, `get-internal-docs` |
| **Task & Tracker IO** | `TodoWriteTool`, `TaskCreateTool`, `TaskUpdateTool` | `manager` | `write-todos`, `complete-task`, `trackerTools` |
| **Strategic / Plan Modes** | `EnterPlanModeTool`, `ExitPlanModeTool` | `config_rules` | `enter-plan-mode`, `exit-plan-mode`, `jit-context` |
| **Human Interaction** | `AskUserQuestionTool` | *Pre-configured via client UI* | `ask-user` |
| **Memory & Knowledge** | `agentMemory`, `BriefTool` | `mention_counts`, `injection` | `memoryTool`, `topicTool` |
| **MCP & External Tools** | `MCPTool`, `ListMcpResourcesTool`, `McpAuthTool` | `invocation_utils` | `mcp-tool`, `mcp-client`, `mcp-client-manager` |
| **Sub-agent / Team Ops** | `AgentTool`, `TeamCreateTool`, `SendMessageTool` | `model` | `activate-skill`, `modifiable-tool` |
| **Sandboxing / Worktree** | `EnterWorktreeTool`, `ExitWorktreeTool` | `env_var_dependencies` | *N/A* |
