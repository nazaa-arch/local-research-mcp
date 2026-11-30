"""CLI entrypoint for local-research-mcp."""

import argparse
import json
from pathlib import Path
import sys

from local_research.engine import read_document_text, search_documents, summarize_text


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="local-research", description="Local-first research & summary CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    s_p = sub.add_parser("search", help="Search local documents with BM25")
    s_p.add_argument("root", type=Path)
    s_p.add_argument("query", type=str)
    s_p.add_argument("--top-k", type=int, default=5)

    sum_p = sub.add_parser("summarize", help="Generate extractive summary of a local file")
    sum_p.add_argument("file", type=Path)
    sum_p.add_argument("--sentences", type=int, default=3)

    args = parser.parse_args(argv)
    if args.command == "search":
        print(json.dumps(search_documents(args.root, args.query, args.top_k), indent=2, ensure_ascii=False))
        return 0
    if args.command == "summarize":
        text = read_document_text(args.file)
        print(json.dumps(summarize_text(text, args.sentences), indent=2, ensure_ascii=False))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
