#!/usr/bin/env python3
"""Bing Web Search Tool."""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

import requests


class BingSearchTool:
    """Web search tool using Bing Search APIs."""

    WEB_ENDPOINT = "https://api.bing.microsoft.com/v7.0/search"
    NEWS_ENDPOINT = "https://api.bing.microsoft.com/v7.0/news/search"

    def __init__(self, config_path: Optional[Path] = None):
        self.config_path = config_path or Path(__file__).with_name("config.json")
        self.config = self._load_config()
        self.api_key = self.config.get("api_key", "").strip()
        if not self.api_key or self.api_key.startswith("YOUR_"):
            raise ValueError("Bing API key not configured. Update config.json with a valid api_key.")

    def _load_config(self) -> Dict:
        try:
            with open(self.config_path, "r", encoding="utf-8") as handle:
                return json.load(handle)
        except FileNotFoundError as exc:
            raise ValueError(f"Config file not found: {self.config_path}") from exc
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON in config file: {self.config_path}") from exc

    @staticmethod
    def _freshness_from_time_range(time_range: Optional[str]) -> Optional[str]:
        mapping = {"d": "Day", "w": "Week", "m": "Month", "y": "Month"}
        return mapping.get(time_range) if time_range else None

    def search(self, query: str, max_results: int = 5, time_range: Optional[str] = None) -> List[Dict]:
        params = {"q": query, "count": max_results, "textDecorations": False, "textFormat": "Raw"}
        freshness = self._freshness_from_time_range(time_range)
        if freshness:
            params["freshness"] = freshness
        return self._request_and_normalize(self.WEB_ENDPOINT, params, news=False)

    def search_news(self, query: str, max_results: int = 5, time_range: Optional[str] = None) -> List[Dict]:
        params = {"q": query, "count": max_results, "textFormat": "Raw"}
        freshness = self._freshness_from_time_range(time_range)
        if freshness:
            params["freshness"] = freshness
        return self._request_and_normalize(self.NEWS_ENDPOINT, params, news=True)

    def _request_and_normalize(self, endpoint: str, params: Dict, news: bool) -> List[Dict]:
        headers = {"Ocp-Apim-Subscription-Key": self.api_key}
        try:
            response = requests.get(endpoint, headers=headers, params=params, timeout=20)
            response.raise_for_status()
            data = response.json()
        except requests.RequestException as exc:
            print(f"Search request failed: {exc}", file=sys.stderr)
            return []
        except ValueError as exc:
            print(f"Invalid response payload: {exc}", file=sys.stderr)
            return []

        items = data.get("value", []) if news else data.get("webPages", {}).get("value", [])
        normalized = []
        for item in items:
            normalized.append(
                {
                    "title": item.get("name", "No Title"),
                    "url": item.get("url", ""),
                    "description": item.get("description") or item.get("snippet") or "",
                    "source": item.get("provider", [{}])[0].get("name") if news else item.get("displayUrl", ""),
                    "published": item.get("datePublished", ""),
                }
            )
        return normalized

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


def interactive_mode(search_tool: BingSearchTool):
    print("\n" + "=" * 80)
    print("INTERACTIVE BING SEARCH")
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
    parser = argparse.ArgumentParser(description="Web Search Tool - Search the web using Bing")
    parser.add_argument("query", nargs="?", help="Search query string")
    parser.add_argument("--max-results", "-n", type=int, default=5, help="Number of results to return")
    parser.add_argument("--output", "-o", choices=["text", "json"], default="text", help="Output format")
    parser.add_argument("--news", action="store_true", help="Search for news articles only")
    parser.add_argument("--interactive", "-i", action="store_true", help="Run in interactive mode")
    parser.add_argument("--save", "-s", metavar="FILE", help="Save results to file")
    parser.add_argument("--time-range", "-t", choices=["d", "w", "m", "y"], help="Time filter")
    args = parser.parse_args()

    try:
        search_tool = BingSearchTool()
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

    results = (
        search_tool.search_news(args.query, max_results=args.max_results, time_range=args.time_range)
        if args.news
        else search_tool.search(args.query, max_results=args.max_results, time_range=args.time_range)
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
