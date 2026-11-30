"""Minimal stdio MCP server for local-first research & summarization."""

import argparse
import json
from pathlib import Path
import sys
from typing import Any, Dict

from local_research.engine import list_documents, read_document_text, search_documents, summarize_text

TOOLS = [
    {
        "name": "list_indexed_files",
        "description": "List supported research files under the configured local directory.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "search_local_docs",
        "description": "Search local research documents using BM25 ranking.",
        "inputSchema": {
            "type": "object",
            "properties": {"query": {"type": "string"}, "top_k": {"type": "integer"}},
            "required": ["query"],
        },
    },
    {
        "name": "summarize_file",
        "description": "Create an offline extractive summary for a local file.",
        "inputSchema": {
            "type": "object",
            "properties": {"path": {"type": "string"}, "sentences": {"type": "integer"}},
            "required": ["path"],
        },
    },
]


def handle_request(req: Dict[str, Any], root: Path) -> Dict[str, Any]:
    req_id = req.get("id")
    method = req.get("method")
    params = req.get("params", {})

    if method == "initialize":
        result = {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "local-research-mcp", "version": "0.1.0"},
        }
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        name = params.get("name")
        args = params.get("arguments", {})
        if name == "list_indexed_files":
            payload = [str(p) for p in list_documents(root)]
        elif name == "search_local_docs":
            payload = search_documents(root, args.get("query", ""), int(args.get("top_k", 5)))
        elif name == "summarize_file":
            target = (root / args["path"]).resolve() if not Path(args["path"]).is_absolute() else Path(args["path"])
            payload = summarize_text(read_document_text(target), int(args.get("sentences", 3)))
        else:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown tool: {name}"}}
        result = {"content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}]}
    else:
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown method: {method}"}}

    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        resp = handle_request(json.loads(line), args.root)
        sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
