import streamlit as st
from arxiv_client import search_arxiv
from summarizer import summarize_text
import requests
import xml.etree.ElementTree as ET

st.set_page_config(page_title="Paper Summarizer", page_icon="📚")
st.title("📚 Research Paper Summarizer")

st.write("Summarize research papers from [arXiv.org](https://arxiv.org).")
mode = st.radio("Choose input mode:", ["Search by topic", "Summarize from link"])

# ----------------------------------------------------------
# Helper: Fetch a paper directly by its arXiv ID
# ----------------------------------------------------------
def fetch_paper_by_id(paper_id):
    url = f"http://export.arxiv.org/api/query?id_list={paper_id}"
    response = requests.get(url)
    if response.status_code != 200:
        return None

    root = ET.fromstring(response.text)
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    entry = root.find("atom:entry", ns)
    if entry is None:
        return None

    title = entry.find("atom:title", ns).text.strip()
    summary = entry.find("atom:summary", ns).text.strip()
    authors = [a.find("atom:name", ns).text for a in entry.findall("atom:author", ns)]
    link = entry.find("atom:link", ns).attrib.get("href", "")
    published = entry.find("atom:published", ns).text.strip()

    return {
        "title": title,
        "summary": summary,
        "authors": authors,
        "link": link,
        "published": published,
    }

def extract_paper_id(url):
    url = url.strip()
    if "arxiv.org/abs/" in url:
        return url.split("arxiv.org/abs/")[-1].split("v")[0]
    elif "arxiv.org/pdf/" in url:
        return url.split("arxiv.org/pdf/")[-1].split(".pdf")[0]
    return None

# ----------------------------------------------------------
# Mode 1: Search by topic
# ----------------------------------------------------------
if mode == "Search by topic":
    topic = st.text_input("Enter a topic to search on arXiv:", "machine learning")
    num_papers = st.slider("Number of papers", 1, 5, 3)

    if st.button("Search and Summarize"):
        with st.spinner("Fetching papers..."):
            papers = search_arxiv(topic, max_results=num_papers)
        if not papers:
            st.warning("No papers found.")
        else:
            for paper in papers:
                st.subheader(paper["title"])
                st.caption(f"Authors: {', '.join(paper['authors'])}")
                st.caption(f"Published: {paper['published']}")
                st.markdown(f"[Read on arXiv]({paper['link']})")
                st.write("**Original Abstract:**")
                st.write(paper["summary"])
                st.write("**Summary:**")
                st.write(summarize_text(paper["summary"]))
                st.divider()

# ----------------------------------------------------------
# Mode 2: Summarize from link
# ----------------------------------------------------------
else:
    paper_url = st.text_input("Paste an arXiv link:", "https://arxiv.org/abs/2401.00001")

    if st.button("Fetch and Summarize Paper"):
        paper_id = extract_paper_id(paper_url)
        if not paper_id:
            st.error("Invalid link. Please paste a valid arXiv URL.")
        else:
            with st.spinner("Fetching paper..."):
                paper = fetch_paper_by_id(paper_id)
            if not paper:
                st.error("No paper found for that ID.")
            else:
                st.subheader(paper["title"])
                st.caption(f"Authors: {', '.join(paper['authors'])}")
                st.caption(f"Published: {paper['published']}")
                st.markdown(f"[Read on arXiv]({paper['link']})")
                st.write("**Original Abstract:**")
                st.write(paper["summary"])
                st.write("**Summary:**")
                st.write(summarize_text(paper["summary"]))
