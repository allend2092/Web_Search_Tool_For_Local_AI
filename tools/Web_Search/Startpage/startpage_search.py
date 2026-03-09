#!/usr/bin/env python3
"""Startpage Search Tool."""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


class StartpageSearchTool:
    """Web search tool using Startpage's public web search pages."""

    def __init__(self, config_path: Optional[Path] = None):
        self.config_path = config_path or Path(__file__).with_name("config.json")
        self.config = self._load_config()
        self.base_url = self.config.get("base_url", "https://www.startpage.com").rstrip("/")

    def _load_config(self) -> Dict:
        try:
            with open(self.config_path, "r", encoding="utf-8") as handle:
                return json.load(handle)
        except FileNotFoundError:
            return {"base_url": "https://www.startpage.com", "api_key": ""}
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON in config file: {self.config_path}") from exc

    @staticmethod
    def _time_range_value(time_range: Optional[str]) -> Optional[str]:
        mapping = {"d": "day", "w": "week", "m": "month", "y": "year"}
        return mapping.get(time_range) if time_range else None

    def search(self, query: str, max_results: int = 5, time_range: Optional[str] = None, news: bool = False) -> List[Dict]:
        endpoint = urljoin(self.base_url + "/", "sp/search")
        params = {
            "query": query,
            "cat": "news" if news else "web",
            "language": "english",
        }
        time_range_value = self._time_range_value(time_range)
        if time_range_value:
            params["with_date"] = time_range_value

        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; StartpageSearchTool/1.0)",
            "Accept-Language": "en-US,en;q=0.9",
        }

        try:
            response = requests.get(endpoint, params=params, headers=headers, timeout=20)
            response.raise_for_status()
        except requests.RequestException as exc:
            print(f"Search request failed: {exc}", file=sys.stderr)
            return []

        return self._parse_results(response.text, max_results)

    @staticmethod
    def _parse_results(html: str, max_results: int) -> List[Dict]:
        soup = BeautifulSoup(html, "html.parser")
        results: List[Dict] = []

        blocks = soup.select("div.w-gl__result")
        if not blocks:
            blocks = soup.select("article.result")

        for block in blocks[:max_results]:
            title_tag = block.select_one("h3") or block.select_one("a.w-gl__result-title")
            link_tag = block.select_one("a.w-gl__result-title") or block.select_one("a")
            description_tag = block.select_one("p.w-gl__description") or block.select_one("p")

            title = title_tag.get_text(" ", strip=True) if title_tag else "No Title"
            url = link_tag.get("href", "") if link_tag else ""
            description = description_tag.get_text(" ", strip=True) if description_tag else ""

            if title or url:
                results.append({"title": title, "url": url, "description": description})

        return results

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


def interactive_mode(search_tool: StartpageSearchTool):
    print("\n" + "=" * 80)
    print("INTERACTIVE STARTPAGE SEARCH")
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
    parser = argparse.ArgumentParser(description="Web Search Tool - Search the web using Startpage")
    parser.add_argument("query", nargs="?", help="Search query string")
    parser.add_argument("--max-results", "-n", type=int, default=5, help="Number of results to return")
    parser.add_argument("--output", "-o", choices=["text", "json"], default="text", help="Output format")
    parser.add_argument("--news", action="store_true", help="Search for news articles only")
    parser.add_argument("--interactive", "-i", action="store_true", help="Run in interactive mode")
    parser.add_argument("--save", "-s", metavar="FILE", help="Save results to file")
    parser.add_argument("--time-range", "-t", choices=["d", "w", "m", "y"], help="Time filter")
    args = parser.parse_args()

    try:
        search_tool = StartpageSearchTool()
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
