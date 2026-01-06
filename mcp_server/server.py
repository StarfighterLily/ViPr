"""Stdout-based MCP server for ViPr.

Provides tools to list/load/run ViPr graphs, generate snapshots, and
share graph data with MCP clients (LLMs or agents).
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List

# Keep pygame quiet in headless MCP mode
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Content, ImageContent, TextContent, Tool

try:
    from mcp.types import InitializationOptions  # type: ignore
except ImportError:
    class InitializationOptions:  # fallback for older mcp versions
        def __init__(
            self,
            capabilities=None,
            server_name: str | None = None,
            server_version: str | None = None,
            website_url: str | None = None,
            icons=None,
            instructions: str | None = None,
        ):
            self.capabilities = capabilities or {}
            self.server_name = server_name or "ViPr-MCP"
            self.server_version = server_version or "dev"
            self.website_url = website_url or "https://github.com"
            self.icons = icons or []
            self.instructions = instructions or ""

# Support running as `python mcp_server/server.py` without installing package
if "mcp_server" not in sys.modules:
    sys.path.append(str(Path(__file__).resolve().parent.parent))

from mcp_server.session import GraphSession

# Resolve graphs directory robustly: prefer env, else repo-relative absolute path
BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_GRAPHS_DIR = str(BASE_DIR / "graphs")
GRAPHS_DIR = os.getenv("VIPR_GRAPHS_DIR", DEFAULT_GRAPHS_DIR)

server = Server("vipr-mcp")
session = GraphSession(graphs_directory=GRAPHS_DIR)


def _tool(name: str, description: str, schema: Dict[str, Any]) -> Tool:
    # mcp Tool uses camelCase inputSchema
    return Tool(name=name, description=description, inputSchema=schema)


tools: List[Tool] = [
    # Graph Management
    _tool(
        "list_graphs",
        "List saved ViPr graphs in the graphs directory",
        {"type": "object", "properties": {}, "required": []},
    ),
    _tool(
        "load_graph",
        "Load a graph into the active session by filename",
        {
            "type": "object",
            "properties": {"filename": {"type": "string"}},
            "required": ["filename"],
        },
    ),
    _tool(
        "graph_summary",
        "Return node and connection counts plus node metadata for the active graph",
        {
            "type": "object",
            "properties": {"filename": {"type": "string"}},
            "required": [],
        },
    ),
    _tool(
        "save_graph",
        "Persist the active graph to disk under a new filename",
        {
            "type": "object",
            "properties": {"filename": {"type": "string"}},
            "required": ["filename"],
        },
    ),
    _tool(
        "export_graph",
        "Return the active graph as JSON for sharing or inspection",
        {
            "type": "object",
            "properties": {"filename": {"type": "string"}},
            "required": [],
        },
    ),
    _tool(
        "cleanup_graph",
        "Repair and prune invalid connections in the active graph",
        {
            "type": "object",
            "properties": {"filename": {"type": "string"}},
            "required": [],
        },
    ),
    _tool(
        "clear_graph",
        "Clear all nodes and connections from the active graph",
        {
            "type": "object",
            "properties": {},
            "required": [],
        },
    ),
    _tool(
        "clear_connections",
        "Clear all connections while keeping nodes in the active graph",
        {
            "type": "object",
            "properties": {},
            "required": [],
        },
    ),
    _tool(
        "new_graph",
        "Create a new empty graph, clearing existing state",
        {
            "type": "object",
            "properties": {},
            "required": [],
        },
    ),
    _tool(
        "reinitialize_session",
        "Reset the entire session to a fresh state, clearing all graphs and execution state",
        {
            "type": "object",
            "properties": {},
            "required": [],
        },
    ),
    
    # Graph Execution
    _tool(
        "run_graph",
        "Execute the active graph with optional input overrides",
        {
            "type": "object",
            "properties": {
                "filename": {"type": "string"},
                "overrides": {"type": "object"},
                "max_iterations": {"type": "integer", "minimum": 1},
                "convergence_epsilon": {"type": "number", "minimum": 0},
            },
            "required": [],
        },
    ),
    _tool(
        "generate_code",
        "Generate standalone Python code from the active graph",
        {
            "type": "object",
            "properties": {
                "filename": {"type": "string"},
                "include_imports": {"type": "boolean"},
            },
            "required": [],
        },
    ),
    
    # Node Management
    _tool(
        "create_node",
        "Add a new node to the active graph by type name",
        {
            "type": "object",
            "properties": {
                "node_type": {"type": "string"},
                "title": {"type": "string"},
                "x": {"type": "number"},
                "y": {"type": "number"},
                "properties": {"type": "object"},
            },
            "required": ["node_type"],
        },
    ),
    _tool(
        "delete_node",
        "Remove a node and its connections from the active graph",
        {
            "type": "object",
            "properties": {
                "node_id": {"type": "string"},
                "node_title": {"type": "string"},
            },
            "required": [],
        },
    ),
    _tool(
        "update_node",
        "Modify properties of an existing node in the active graph",
        {
            "type": "object",
            "properties": {
                "node_id": {"type": "string"},
                "node_title": {"type": "string"},
                "new_title": {"type": "string"},
                "x": {"type": "number"},
                "y": {"type": "number"},
                "properties": {"type": "object"},
            },
            "required": [],
        },
    ),
    _tool(
        "query_nodes",
        "Search for nodes in the active graph by type, title, or properties",
        {
            "type": "object",
            "properties": {
                "node_type": {"type": "string"},
                "title_pattern": {"type": "string"},
                "has_property": {"type": "string"},
            },
            "required": [],
        },
    ),
    
    # Connection Management
    _tool(
        "connect_nodes",
        "Create a connection between two nodes in the active graph",
        {
            "type": "object",
            "properties": {
                "source_node_id": {"type": "string"},
                "source_node_title": {"type": "string"},
                "source_socket": {"type": "string"},
                "target_node_id": {"type": "string"},
                "target_node_title": {"type": "string"},
                "target_socket": {"type": "string"},
            },
            "required": [],
        },
    ),
    
    # Validation & Discovery
    _tool(
        "validate_graph",
        "Check the active graph for type errors, cycles, and structural issues",
        {
            "type": "object",
            "properties": {"filename": {"type": "string"}},
            "required": [],
        },
    ),
    _tool(
        "list_node_types",
        "Get all available node types with their input/output schemas",
        {
            "type": "object",
            "properties": {
                "category": {"type": "string"},
                "search": {"type": "string"},
            },
            "required": [],
        },
    ),
    
    # Visualization
    _tool(
        "snapshot_graph",
        "Generate a PNG snapshot of the active graph for visual inspection",
        {
            "type": "object",
            "properties": {
                "filename": {"type": "string"},
                "output_path": {"type": "string"},
            },
            "required": [],
        },
    ),
]


@server.list_tools()
async def list_tools() -> List[Tool]:
    return tools


def _as_text(payload: Any) -> TextContent:
    return TextContent(type="text", text=json.dumps(payload, indent=2))


def _error(message: str) -> List[Content]:
    return [_as_text({"success": False, "error": message})]


def _ensure_loaded(filename: str | None) -> None:
    if filename:
        session.load_graph(filename)
    elif not session.nodes:
        raise ValueError("No graph loaded; provide a filename")


@server.call_tool()
async def call_tool(name: str, arguments: Dict[str, Any] | None) -> List[Content]:
    args = arguments or {}
    try:
        # Graph Management
        if name == "list_graphs":
            graphs = session.list_graphs()
            return [_as_text({"graphs": graphs})]

        if name == "load_graph":
            filename = args.get("filename")
            if not filename:
                return _error("Missing filename")
            summary = session.load_graph(filename)
            return [_as_text({"success": True, "summary": summary})]

        if name == "graph_summary":
            filename = args.get("filename")
            _ensure_loaded(filename)
            summary = session.describe_graph()
            return [_as_text({"success": True, "summary": summary})]

        if name == "save_graph":
            filename = args.get("filename")
            if not filename:
                return _error("Missing filename")
            if not session.nodes:
                return _error("No active graph to save")
            path = session.save_graph(filename)
            return [_as_text({"success": True, "path": path})]

        if name == "export_graph":
            filename = args.get("filename")
            _ensure_loaded(filename)
            exported = session.export_graph()
            return [TextContent(type="text", text=exported)]

        if name == "cleanup_graph":
            filename = args.get("filename")
            _ensure_loaded(filename)
            result = session.cleanup_graph()
            return [_as_text({"success": True, **result})]

        if name == "clear_graph":
            result = session.clear_graph()
            return [_as_text(result)]

        if name == "clear_connections":
            _ensure_loaded(None)
            result = session.clear_connections()
            return [_as_text(result)]

        if name == "new_graph":
            result = session.new_graph()
            return [_as_text(result)]

        if name == "reinitialize_session":
            result = session.reinitialize_session()
            return [_as_text(result)]

        # Graph Execution
        if name == "run_graph":
            filename = args.get("filename")
            _ensure_loaded(filename)
            result = session.run_graph(
                input_overrides=args.get("overrides"),
                max_iterations=int(args.get("max_iterations", 100)),
                convergence_epsilon=float(args.get("convergence_epsilon", 1e-6)),
            )
            return [_as_text(result)]

        if name == "generate_code":
            filename = args.get("filename")
            _ensure_loaded(filename)
            code = session.generate_code(
                include_imports=args.get("include_imports", True)
            )
            return [TextContent(type="text", text=code)]

        # Node Management
        if name == "create_node":
            # Allow creating nodes even if no graph has been loaded yet.
            # The GraphSession supports building graphs from scratch.
            result = session.create_node(
                node_type=args.get("node_type"),
                title=args.get("title"),
                x=args.get("x", 100),
                y=args.get("y", 100),
                properties=args.get("properties", {}),
            )
            return [_as_text(result)]

        if name == "delete_node":
            _ensure_loaded(None)
            result = session.delete_node(
                node_id=args.get("node_id"),
                node_title=args.get("node_title"),
            )
            return [_as_text(result)]

        if name == "update_node":
            _ensure_loaded(None)
            result = session.update_node(
                node_id=args.get("node_id"),
                node_title=args.get("node_title"),
                new_title=args.get("new_title"),
                x=args.get("x"),
                y=args.get("y"),
                properties=args.get("properties", {}),
            )
            return [_as_text(result)]

        if name == "query_nodes":
            _ensure_loaded(None)
            result = session.query_nodes(
                node_type=args.get("node_type"),
                title_pattern=args.get("title_pattern"),
                has_property=args.get("has_property"),
            )
            return [_as_text(result)]

        # Connection Management
        if name == "connect_nodes":
            _ensure_loaded(None)
            result = session.connect_nodes(
                source_node_id=args.get("source_node_id"),
                source_node_title=args.get("source_node_title"),
                source_socket=args.get("source_socket"),
                target_node_id=args.get("target_node_id"),
                target_node_title=args.get("target_node_title"),
                target_socket=args.get("target_socket"),
            )
            return [_as_text(result)]

        # Validation & Discovery
        if name == "validate_graph":
            filename = args.get("filename")
            _ensure_loaded(filename)
            result = session.validate_graph()
            return [_as_text(result)]

        if name == "list_node_types":
            result = session.list_node_types(
                category=args.get("category"),
                search=args.get("search"),
            )
            return [_as_text(result)]

        # Visualization
        if name == "snapshot_graph":
            filename = args.get("filename")
            _ensure_loaded(filename)
            base_name = session.active_graph or "graph"
            if base_name.endswith(".json"):
                base_name = base_name[:-5]
            output_path = args.get("output_path") or os.path.join(
                GRAPHS_DIR, "snapshots", f"{base_name}.png"
            )
            snapshot = session.snapshot_graph(output_path=output_path)
            return [
                _as_text(
                    {
                        "success": True,
                        "path": snapshot.path,
                        "width": snapshot.width,
                        "height": snapshot.height,
                    }
                ),
                ImageContent(type="image", data=snapshot.image_base64, mimeType="image/png"),
            ]

        return _error(f"Unknown tool: {name}")
    except Exception as exc:  # pylint: disable=broad-except
        return _error(f"{type(exc).__name__}: {exc}")


async def main() -> None:
    async with stdio_server() as (reader, writer):
        init_opts = InitializationOptions(
            capabilities={"tools": {}},
            server_name="ViPr-MCP",
            server_version="dev",
            website_url="https://github.com",
            icons=[],
            instructions="ViPr MCP server for graph control",
        )
        await server.run(reader, writer, initialization_options=init_opts)


if __name__ == "__main__":
    asyncio.run(main())
