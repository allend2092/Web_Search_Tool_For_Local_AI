#!/usr/bin/env python3
"""Google Custom Search Tool."""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

import requests


class GoogleCustomSearchTool:
    """Web search tool using Google Custom Search JSON API."""

    ENDPOINT = "https://www.googleapis.com/customsearch/v1"

    def __init__(self, config_path: Optional[Path] = None):
        self.config_path = config_path or Path(__file__).with_name("config.json")
        self.config = self._load_config()
        self.api_key = self.config.get("api_key", "").strip()
        self.cx = self.config.get("cx", "").strip()
        if not self.api_key or self.api_key.startswith("YOUR_"):
            raise ValueError("Google API key not configured. Update config.json with a valid api_key.")
        if not self.cx or self.cx.startswith("YOUR_"):
            raise ValueError("Google CX not configured. Update config.json with a valid cx value.")

    def _load_config(self) -> Dict:
        try:
            with open(self.config_path, "r", encoding="utf-8") as handle:
                return json.load(handle)
        except FileNotFoundError as exc:
            raise ValueError(f"Config file not found: {self.config_path}") from exc
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON in config file: {self.config_path}") from exc

    @staticmethod
    def _date_restrict(time_range: Optional[str]) -> Optional[str]:
        mapping = {"d": "d1", "w": "w1", "m": "m1", "y": "y1"}
        return mapping.get(time_range) if time_range else None

    def search(self, query: str, max_results: int = 5, time_range: Optional[str] = None, news: bool = False) -> List[Dict]:
        params = {
            "key": self.api_key,
            "cx": self.cx,
            "q": query,
            "num": max(1, min(max_results, 10)),
        }
        date_restrict = self._date_restrict(time_range)
        if date_restrict:
            params["dateRestrict"] = date_restrict
        if news:
            params["tbm"] = "nws"

        try:
            response = requests.get(self.ENDPOINT, params=params, timeout=20)
            response.raise_for_status()
            data = response.json()
        except requests.RequestException as exc:
            print(f"Search request failed: {exc}", file=sys.stderr)
            return []
        except ValueError as exc:
            print(f"Invalid response payload: {exc}", file=sys.stderr)
            return []

        items = data.get("items", [])
        return [
            {
                "title": item.get("title", "No Title"),
                "url": item.get("link", ""),
                "description": item.get("snippet", ""),
                "display_link": item.get("displayLink", ""),
            }
            for item in items
        ]

    @staticmethod
    def format_results_text(results: List[Dict], query: str) -> str:
        lines = [
            "=" * 80,
            f"SEARCH RESULTS: {query}",
            f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"Results Found: {len(results)}",
            "=" * 80,
            "",
        ]
        for idx, result in enumerate(results, 1):
            lines.append(f"{idx}. {result.get('title', 'No Title')}")
            lines.append(f"   URL: {result.get('url', '')}")
            lines.append(f"   {result.get('description', '')}")
            lines.append("")
        return "\n".join(lines)

    @staticmethod
    def format_results_json(results: List[Dict], query: str) -> str:
        payload = {
            "query": query,
            "timestamp": datetime.now().isoformat(),
            "result_count": len(results),
            "results": results,
        }
        return json.dumps(payload, indent=2)


def interactive_mode(search_tool: GoogleCustomSearchTool):
    print("\n" + "=" * 80)
    print("INTERACTIVE GOOGLE CUSTOM SEARCH")
    print("Type 'quit' or 'exit' to stop")
    print("=" * 80 + "\n")
    while True:
        try:
            query = input("Search query: ").strip()
            if query.lower() in {"quit", "exit", "q"}:
                print("\nGoodbye!")
                break
            if not query:
                continue
            results = search_tool.search(query, max_results=5)
            print(search_tool.format_results_text(results, query) if results else "No results found.\n")
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as exc:
            print(f"Error: {exc}\n")


def main():
    parser = argparse.ArgumentParser(description="Web Search Tool - Search the web using Google Custom Search")
    parser.add_argument("query", nargs="?", help="Search query string")
    parser.add_argument("--max-results", "-n", type=int, default=5, help="Number of results to return")
    parser.add_argument("--output", "-o", choices=["text", "json"], default="text", help="Output format")
    parser.add_argument("--news", action="store_true", help="Search for news articles only")
    parser.add_argument("--interactive", "-i", action="store_true", help="Run in interactive mode")
    parser.add_argument("--save", "-s", metavar="FILE", help="Save results to file")
    parser.add_argument("--time-range", "-t", choices=["d", "w", "m", "y"], help="Time filter")
    args = parser.parse_args()

    try:
        search_tool = GoogleCustomSearchTool()
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    if args.interactive:
        interactive_mode(search_tool)
        return

    if not args.query:
        parser.print_help()
        print("\nERROR: Search query required (unless using --interactive)")
        sys.exit(1)

    results = search_tool.search(
        args.query,
        max_results=args.max_results,
        time_range=args.time_range,
        news=args.news,
    )

    if not results:
        print("No results found.")
        return

    output = (
        search_tool.format_results_json(results, args.query)
        if args.output == "json"
        else search_tool.format_results_text(results, args.query)
    )
    print(output)

    if args.save:
        try:
            with open(args.save, "w", encoding="utf-8") as handle:
                handle.write(output)
            print(f"\nResults saved to: {args.save}")
        except OSError as exc:
            print(f"\nError saving file: {exc}", file=sys.stderr)


if __name__ == "__main__":
    main()
