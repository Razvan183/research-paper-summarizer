import requests
import xml.etree.ElementTree as ET
import urllib.parse

def search_arxiv(query, max_results=5, categories=None):
    """
    Fetch recent arXiv papers for a given query.
    Searches in title and abstract, optionally filtered by categories (e.g. ['cs', 'math']).
    """
    base_url = "http://export.arxiv.org/api/query"

    # Handle phrases and encoding correctly
    quoted_query = f'"{query}"' if " " in query else query
    encoded_query = urllib.parse.quote_plus(quoted_query)

    # Build the core search part
    search_query = f"ti:{encoded_query}+OR+abs:{encoded_query}"

    # Optional category filtering
    if categories:
        cat_filter = "+OR+".join([f"cat:{c}*" for c in categories])
        search_query = f"({search_query})+AND+({cat_filter})"

    # Construct URL
    url = (
        f"{base_url}?search_query={search_query}"
        f"&start=0&max_results={max_results}"
        f"&sortBy=submittedDate&sortOrder=descending"
    )

    response = requests.get(url)
    response.raise_for_status()

    root = ET.fromstring(response.text)
    ns = {"atom": "http://www.w3.org/2005/Atom"}

    papers = []
    for entry in root.findall("atom:entry", ns):
        papers.append({
            "title": entry.find("atom:title", ns).text.strip(),
            "summary": entry.find("atom:summary", ns).text.strip(),
            "authors": [a.find("atom:name", ns).text for a in entry.findall("atom:author", ns)],
            "link": entry.find("atom:link", ns).attrib.get("href", ""),
            "published": entry.find("atom:published", ns).text.strip(),
        })

    return papers
