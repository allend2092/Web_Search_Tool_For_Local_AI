#!/usr/bin/env python3
"""
Web Search Tool - DuckDuckGo Search Interface
Author: OpenCode Agent (Kimi-K2.5)
Created: 2026-03-02

This tool provides automated web search capabilities using DuckDuckGo.
No API key required.

REQUIREMENTS:
    pip install ddgs

USAGE:
    python web_search.py "your search query"
    python web_search.py "your query" --max-results 10
    python web_search.py "your query" --output json
    python web_search.py --interactive
"""

import sys
import argparse
import json
from datetime import datetime
from typing import List, Dict, Optional

try:
    from ddgs import DDGS
except ImportError:
    print("ERROR: Required library not installed.")
    print("\nPlease install with: pip install ddgs")
    print("\nOr run: pip install -r requirements.txt")
    sys.exit(1)


class WebSearchTool:
    """Web search tool using DuckDuckGo."""
    
    def __init__(self):
        self.ddgs = DDGS()
    
    def search(
        self, 
        query: str, 
        max_results: int = 5,
        region: str = "wt-wt",
        safe_search: str = "moderate",
        time_range: Optional[str] = None
    ) -> List[Dict]:
        """
        Perform a web search.
        
        Args:
            query: Search query string
            max_results: Number of results to return (default: 5)
            region: Region code (default: wt-wt for worldwide)
            safe_search: Safe search level (on, moderate, off)
            time_range: Time filter (d=day, w=week, m=month, y=year)
        
        Returns:
            List of search results as dictionaries
        """
        try:
            results = self.ddgs.text(
                query=query,
                region=region,
                safesearch=safe_search,
                timelimit=time_range,
                max_results=max_results
            )
            return list(results)
        except Exception as e:
            print(f"Search error: {e}", file=sys.stderr)
            return []
    
    def search_news(
        self,
        query: str,
        max_results: int = 5,
        time_range: Optional[str] = None
    ) -> List[Dict]:
        """Search for news articles."""
        try:
            results = self.ddgs.news(
                query=query,
                timelimit=time_range,
                max_results=max_results
            )
            return list(results)
        except Exception as e:
            print(f"News search error: {e}", file=sys.stderr)
            return []
    
    def format_results_text(self, results: List[Dict], query: str) -> str:
        """Format results as readable text."""
        output = []
        output.append("=" * 80)
        output.append(f"SEARCH RESULTS: {query}")
        output.append(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        output.append(f"Results Found: {len(results)}")
        output.append("=" * 80)
        output.append("")
        
        for i, result in enumerate(results, 1):
            title = result.get('title', 'No Title')
            href = result.get('href', 'No URL')
            body = result.get('body', 'No description available')
            
            output.append(f"{i}. {title}")
            output.append(f"   URL: {href}")
            output.append(f"   {body}")
            output.append("")
        
        return "\n".join(output)
    
    def format_results_json(self, results: List[Dict], query: str) -> str:
        """Format results as JSON."""
        output = {
            "query": query,
            "timestamp": datetime.now().isoformat(),
            "result_count": len(results),
            "results": results
        }
        return json.dumps(output, indent=2)


def interactive_mode(search_tool: WebSearchTool):
    """Run in interactive mode."""
    print("\n" + "=" * 80)
    print("INTERACTIVE WEB SEARCH")
    print("Type 'quit' or 'exit' to stop")
    print("=" * 80 + "\n")
    
    while True:
        try:
            query = input("Search query: ").strip()
            
            if query.lower() in ('quit', 'exit', 'q'):
                print("\nGoodbye!")
                break
            
            if not query:
                continue
            
            print("\nSearching...")
            results = search_tool.search(query, max_results=5)
            
            if results:
                print(search_tool.format_results_text(results, query))
            else:
                print("No results found.\n")
                
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Web Search Tool - Search the web using DuckDuckGo",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python web_search.py "python tutorial"
  python web_search.py "network troubleshooting" --max-results 10
  python web_search.py "latest news" --output json
  python web_search.py --interactive
        """
    )
    
    parser.add_argument(
        'query',
        nargs='?',
        help='Search query string'
    )
    
    parser.add_argument(
        '--max-results', '-n',
        type=int,
        default=5,
        help='Number of results to return (default: 5)'
    )
    
    parser.add_argument(
        '--output', '-o',
        choices=['text', 'json'],
        default='text',
        help='Output format (default: text)'
    )
    
    parser.add_argument(
        '--time-range', '-t',
        choices=['d', 'w', 'm', 'y'],
        help='Time range filter (d=day, w=week, m=month, y=year)'
    )
    
    parser.add_argument(
        '--news',
        action='store_true',
        help='Search for news articles only'
    )
    
    parser.add_argument(
        '--interactive', '-i',
        action='store_true',
        help='Run in interactive mode'
    )
    
    parser.add_argument(
        '--save', '-s',
        metavar='FILE',
        help='Save results to file'
    )
    
    args = parser.parse_args()
    
    # Check if library is installed
    try:
        search_tool = WebSearchTool()
    except ImportError:
        print("ERROR: ddgs library not installed.")
        print("\nInstall with: pip install ddgs")
        sys.exit(1)
    
    # Interactive mode
    if args.interactive:
        interactive_mode(search_tool)
        return
    
    # Check for query
    if not args.query:
        parser.print_help()
        print("\nERROR: Search query required (unless using --interactive)")
        sys.exit(1)
    
    # Perform search
    print(f"Searching for: {args.query}\n")
    
    if args.news:
        results = search_tool.search_news(
            args.query,
            max_results=args.max_results,
            time_range=args.time_range
        )
    else:
        results = search_tool.search(
            args.query,
            max_results=args.max_results,
            time_range=args.time_range
        )
    
    if not results:
        print("No results found.")
        sys.exit(0)
    
    # Format output
    if args.output == 'json':
        output = search_tool.format_results_json(results, args.query)
    else:
        output = search_tool.format_results_text(results, args.query)
    
    # Print results
    print(output)
    
    # Save to file if requested
    if args.save:
        try:
            with open(args.save, 'w', encoding='utf-8') as f:
                f.write(output)
            print(f"\nResults saved to: {args.save}")
        except Exception as e:
            print(f"\nError saving file: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
