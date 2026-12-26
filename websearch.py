import os
from tavily import TavilyClient

def search_web(query, max_results=5):
    client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
    response = client.search(
        query,
        max_results=max_results,
        time_range="year",                  # recent pages only
        exclude_domains=["linkedin.com"],
    )

    pages, seen = [], set()
    for r in response["results"]:
        url = r["url"].split("?")[0]        # ignore tracking endings
        if url not in seen:
            seen.add(url)
            pages.append({"title": r["title"], "url": url, "content": r["content"]})
    return pages

if __name__ == "__main__":
    for page in search_web("most popular vector databases right now"):
        print(page["title"])
        print(page["url"], "\n")