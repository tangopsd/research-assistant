import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ATOM = {"a": "http://www.w3.org/2005/Atom"}

def search_arxiv(keywords, max_results=5):
    # Ask for papers containing all the keywords
    query = " AND ".join(f"all:{word}" for word in keywords.split())
    params = urllib.parse.urlencode(
        {"search_query": query, "max_results": max_results}
    )
    url = f"https://export.arxiv.org/api/query?{params}"

    with urllib.request.urlopen(url, timeout=30) as response:
        root = ET.fromstring(response.read())

    papers = []
    for entry in root.findall("a:entry", ATOM):
        papers.append({
            "title": " ".join(entry.findtext("a:title", "", ATOM).split()),
            "url": entry.findtext("a:id", "", ATOM),
            "content": entry.findtext("a:summary", "", ATOM).strip(),
        })
    return papers

# Runs only when you execute this file directly
if __name__ == "__main__":
    for paper in search_arxiv("multimodal embedding dimensionality reduction"):
        print(paper["title"])
        print(paper["url"], "\n")