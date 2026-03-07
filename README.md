# Web Search Tool

A Python-based web search utility using DuckDuckGo. No API key required.

## Installation

1. Install the required library:
```bash
pip install duckduckgo-search
```

Or install from requirements file:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Search
```bash
python web_search.py "python tutorial"
```

### Command-Line Options

```bash
# Get 10 results
python web_search.py "network troubleshooting" --max-results 10

# Output as JSON
python web_search.py "latest news" --output json

# Search news only
python web_search.py "tech news" --news

# Filter by time (d=day, w=week, m=month, y=year)
python web_search.py "recent events" --time-range w

# Save results to file
python web_search.py "documentation" --save results.txt

# Interactive mode
python web_search.py --interactive

# Show help
python web_search.py --help
```

### Windows Batch File

Use the included `web_search.bat` for easy command-line access:
```cmd
web_search "your query here"
web_search --interactive
```

## Features

- **Web Search**: General web search with customizable result count
- **News Search**: Search specifically for news articles
- **Time Filtering**: Limit results to recent content
- **Multiple Output Formats**: Text (readable) or JSON (structured)
- **Interactive Mode**: Continuous search session
- **File Export**: Save results to file

## Examples

```bash
# Search for technical documentation
python web_search.py "VMware NSX best practices"

# Find recent network troubleshooting guides
python web_search.py "Cisco BGP troubleshooting" --time-range m --max-results 10

# Search for news about a topic
python web_search.py "cybersecurity news" --news

# Export results for later analysis
python web_search.py "Python automation scripts" --output json --save python_scripts.json
```

## Notes

- DuckDuckGo has rate limits; excessive use may result in temporary blocks
- No API key required
- Results include title, URL, and description/snippet
- Safe search is set to "moderate" by default

## Files

- `web_search.py` - Main Python script
- `web_search.bat` - Windows batch launcher
- `requirements.txt` - Python dependencies
- `README.md` - This file
