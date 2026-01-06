# Gnosis MCP Server: AI Agent Operations Guide

This guide details how AI agents should leverage the gnosis MCP server tools for maximum efficiency, collaboration, and reliability. Always use gnosis MCP tools for supported operations—avoid manual or shell-based methods.

## Tool-Specific Instructions & Use Cases

### 1. Memory Management
- **Create Memories**: Store key facts, decisions, or context using the memory put tool. Example: Save API keys, user preferences, or session summaries.
- **Query Memories**: Retrieve stored information to avoid redundant work and maintain context continuity. Use for recalling previous actions, configurations, or important data.

### 2. Todo System
- **Create Todos**: Break down complex tasks into actionable items. Use the todo add tool for each step.
- **Track Progress**: Update todo status as you work. Mark items in-progress before starting, and completed immediately after finishing.
- **Review & Organize**: Regularly review the todo list to reprioritize and ensure nothing is missed.

### 3. Note Taking
- **Create Notes**: Document decisions, meeting summaries, or technical details using the note append tool.
- **Summarize & Revise**: Use the note summary tool to condense information. Revise notes for clarity and accuracy.
- **Rollback**: Restore previous note versions if errors or miscommunications occur.

### 4. Metrics & Monitoring
- **Monitor Performance**: Use metrics summary and endpoint metrics tools to track server health, latency, and usage trends.
- **Diagnose Issues**: Review recent requests and endpoint stats to identify bottlenecks or failures.

### 5. Prioritization
- **Manage Priorities**: Add tasks to the priority queue for urgent or important work. Use the priority top tool to focus on high-impact items.
- **Adjust Dynamically**: Reorder priorities as new tasks or emergencies arise.

### 6. JSON & Data Synchronization
- **Generate JSON Patches**: Use the JSON patch tool to compare and synchronize data objects efficiently.
- **Apply Patches**: Update data structures using the JSON apply tool to ensure consistency across systems.

## General Best Practices
- Always prefer gnosis MCP tools for supported operations.
- Document all actions and decisions using the note system for transparency.
- Frequently review and update todos and priorities to stay organized.
- Use memory queries to maintain context and avoid repeating work.
- Monitor metrics to ensure optimal server operation and rapid issue resolution.

By following these detailed instructions, AI agents will maintain efficient, organized, and collaborative workflows within the gnosis MCP environment.