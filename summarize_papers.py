from arxiv_client import search_arxiv
from summarizer import summarize_text

def summarize_papers(topic, num_papers=3):
    print(f"\nSearching for papers about '{topic}'...\n")
    try:
        papers = search_arxiv(topic, max_results=num_papers)
    except Exception as e:
        print(f"Error fetching papers: {e}")
        return

    if not papers:
        print("No papers found.")
        return

    for i, paper in enumerate(papers, start=1):
        print(f"\nPaper {i}: {paper['title']}")
        print(f"Authors: {', '.join(paper['authors'])}")
        print(f"Published: {paper['published']}")
        print(f"Link: {paper['link']}")
        print("\nAbstract:")
        print(paper["summary"])
        print("\nSummary:")
        print(summarize_text(paper["summary"]))
        print("-" * 80)

if __name__ == "__main__":
    topic = input("Enter a research topic: ").strip()
    summarize_papers(topic)
