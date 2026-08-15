from notion_client import Client
import time
import os
import json
import requests
import random
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()

# =========================
# Environment variables
# =========================
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SEMANTIC_SCHOLAR_API_KEY = os.getenv("SEMANTIC_SCHOLAR_API_KEY")
NOTION_TOKEN = os.getenv("NOTION_TOKEN")
NOTION_DATABASE_ID = os.getenv("NOTION_DATABASE_ID")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# Optional: choose which keyword/profile file to use.
# Example: KEYWORD_FILE=keywords_biomaterials.json
KEYWORD_FILE = os.getenv("KEYWORD_FILE", "keywords.json")

# Your current Notion data source ID. Change this if you connect a different Notion database.
NOTION_DATA_SOURCE_ID = os.getenv(
    "NOTION_DATA_SOURCE_ID"
)

if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is missing. Please add it to .env or Railway Variables.")

if not NOTION_TOKEN:
    raise ValueError("NOTION_TOKEN is missing. Please add it to .env or Railway Variables.")

client = OpenAI(api_key=OPENAI_API_KEY)
notion = Client(auth=NOTION_TOKEN)

print("Notion database:", NOTION_DATABASE_ID)
print("Notion data source:", NOTION_DATA_SOURCE_ID)
print("Keyword file:", KEYWORD_FILE)


# =========================
# Config / keyword loading
# =========================
def load_keyword_profile(keyword_file):
    path = Path(keyword_file)
    if not path.exists():
        raise FileNotFoundError(
            f"Keyword file not found: {keyword_file}. "
            "Make sure the JSON file exists in the project root."
        )

    with open(path, "r", encoding="utf-8") as f:
        profile = json.load(f)

    required_fields = ["project_name", "research_topics", "review_topics"]
    for field in required_fields:
        if field not in profile:
            raise ValueError(f"Keyword file missing required field: {field}")

    if not profile["research_topics"]:
        raise ValueError("research_topics cannot be empty.")

    if not profile["review_topics"]:
        raise ValueError("review_topics cannot be empty.")

    return profile


PROFILE = load_keyword_profile(KEYWORD_FILE)
PROJECT_NAME = PROFILE.get("project_name", "AI Research Scout")
FIELD_DESCRIPTION = PROFILE.get("field_description", "interdisciplinary scientific research")
INTEREST_PROFILE = PROFILE.get("interest_profile", "scientifically interesting and useful papers")
RESEARCH_TOPICS = PROFILE["research_topics"]
REVIEW_TOPICS = PROFILE["review_topics"]
EXCLUDE_TERMS = PROFILE.get("exclude_terms", [])


# =========================
# Utility functions
# =========================
def safe_text(value, max_len=1900):
    """Convert any value to safe Notion rich_text content."""
    if value is None:
        return ""
    return str(value)[:max_len]


def clean_query(query):
    """Append exclusion terms if provided in the keyword JSON."""
    if not EXCLUDE_TERMS:
        return query
    exclusions = " ".join([f"-{term}" for term in EXCLUDE_TERMS])
    return f"{query} {exclusions}"


def openalex_abstract_to_text(abstract_inverted_index):
    """
    OpenAlex usually returns abstract_inverted_index rather than a normal abstract.
    This reconstructs readable abstract text.
    """
    if not abstract_inverted_index:
        return ""

    words = []
    for word, positions in abstract_inverted_index.items():
        for position in positions:
            words.append((position, word))

    words.sort(key=lambda x: x[0])
    return " ".join(word for _, word in words)


def get_openalex_metadata(paper):
    """Extract metadata from an OpenAlex work record."""
    title = paper.get("title") or paper.get("display_name") or "Untitled"
    abstract = openalex_abstract_to_text(paper.get("abstract_inverted_index"))

    journal = (
        (paper.get("primary_location") or {})
        .get("source", {})
        .get("display_name", "")
    )

    year = paper.get("publication_year")
    doi = paper.get("doi") or ""
    doi_clean = doi.replace("https://doi.org/", "") if doi else ""

    url = (
        ((paper.get("primary_location") or {}).get("landing_page_url"))
        or doi
        or paper.get("id")
        or None
    )

    citation_count = paper.get("cited_by_count", 0)
    paper_id = paper.get("id") or doi_clean or title

    return {
        "paper_id": paper_id,
        "title": title,
        "abstract": abstract,
        "journal": journal,
        "year": year,
        "doi": doi_clean,
        "url": url,
        "citation_count": citation_count,
    }


def get_semantic_scholar_abstract(title):
    """Fallback abstract retrieval using Semantic Scholar."""
    if not SEMANTIC_SCHOLAR_API_KEY:
        print("Semantic Scholar API key not found; skipping fallback.")
        return None

    url = "https://api.semanticscholar.org/graph/v1/paper/search"
    headers = {"x-api-key": SEMANTIC_SCHOLAR_API_KEY}
    params = {
        "query": title,
        "limit": 1,
        "fields": "title,abstract,year"
    }

    try:
        response = requests.get(url, headers=headers, params=params, timeout=20)

        if response.status_code == 429:
            print("Semantic Scholar rate limit hit; using title only if no abstract.")
            return None

        response.raise_for_status()
        data = response.json()
        papers = data.get("data", [])

        if papers:
            return papers[0].get("abstract")

    except Exception as e:
        print("Semantic Scholar error:", e)

    return None


# =========================
# Literature search
# =========================
def search_openalex():
    """Search OpenAlex using the selected keyword profile."""
    review_probability = float(PROFILE.get("review_probability", 0.2))
    per_page = int(PROFILE.get("per_page", 5))
    max_page = int(PROFILE.get("max_page", 10))

    if random.random() < review_probability:
        query = random.choice(REVIEW_TOPICS)
        paper_mode = "REVIEW"
    else:
        query = random.choice(RESEARCH_TOPICS)
        paper_mode = "RESEARCH"

    query = clean_query(query)

    sort_mode = random.choice(PROFILE.get("sort_modes", [
        "publication_date:desc",
        "publication_date:desc",
        "publication_date:desc",
        "cited_by_count:desc"
    ]))

    page = random.randint(1, max_page)

    url = "https://api.openalex.org/works"
    params = {
        "search": query,
        "per-page": per_page,
        "page": page,
        "sort": sort_mode,
        "mailto": PROFILE.get("contact_email", "yfan8920@gmail.com"),
    }

    headers = {
        "User-Agent": f"mailto:{PROFILE.get('contact_email', 'yfan8920@gmail.com')}"
    }

    print("Project:", PROJECT_NAME)
    print("Mode:", paper_mode)
    print("Query:", query)
    print("Sort:", sort_mode)
    print("Page:", page)

    response = requests.get(url, params=params, headers=headers, timeout=30)
    response.raise_for_status()

    return response.json().get("results", []), paper_mode, query


# =========================
# GPT analysis
# =========================
def analyse_with_gpt(abstract_text, paper_mode, query):
    prompt = f"""
You are an AI research scout for {FIELD_DESCRIPTION}.

Project name: {PROJECT_NAME}
Search mode: {paper_mode}
Search query: {query}
User interest profile: {INTEREST_PROFILE}

Your job is not only to summarise the paper, but to explain why a humanities researcher may want to open it.

Write in a concise, engaging research-scout style.
Every field must contain at least one useful sentence.
Do not leave any field empty.
Do not write "N/A".
If the abstract is limited, infer cautiously from the title and say "Based on the title...".

Focus on:
- central argument, research question, or concept
- method, evidence, corpus, dataset, or digital tool
- new contribution or interpretive insight
- potential reuse in another humanities project
- limitation or caution
- why a researcher in this field may want to read the full paper

Return ONLY valid JSON.
Do not use markdown.
Do not wrap the JSON in ```json.

Use exactly these fields:
{{
  "title": "",
  "hook": "A curiosity-driven one-sentence hook explaining why this paper is worth opening.",
  "field": "The humanities field or topic area this paper belongs to.",
  "method": "A useful sentence describing the method, corpus, evidence, model, dataset, or digital tool.",
  "mechanism": "A useful sentence describing the central argument, principle, or idea.",
  "innovation": "A useful sentence describing the paper's new contribution or interpretive insight.",
  "application": "A useful sentence describing potential reuse, applications, or impact.",
  "limitation": "A useful sentence describing a likely limitation, caution, or missing validation.",
  "why_read": "A useful sentence explaining why a researcher may want to read it.",
  "relevance_score": 0
}}

Abstract or title:
{abstract_text}
"""

    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        input=prompt
    )

    text = response.output_text.strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        print("GPT JSON parsing failed. Raw output:", text[:1000])
        data = {
            "title": "JSON parsing failed",
            "hook": "This paper may be relevant, but the AI output could not be parsed into structured JSON.",
            "field": FIELD_DESCRIPTION,
            "method": "Please check the raw AI output saved in Notion.",
            "mechanism": "Please check the raw AI output saved in Notion.",
            "innovation": "Please check the raw AI output saved in Notion.",
            "application": "Please check the raw AI output saved in Notion.",
            "limitation": "Please check the raw AI output saved in Notion.",
            "why_read": text[:1000] if text else "The AI returned an empty response.",
            "relevance_score": 0,
            "raw_output": text
        }

    defaults = {
        "title": "Untitled",
        "hook": "This paper may contain a useful humanities research idea worth checking.",
        "field": FIELD_DESCRIPTION,
        "method": "The method or strategy was not clearly specified in the available abstract/title.",
        "mechanism": "The core mechanism was not clearly specified, so the full paper may be needed.",
        "innovation": "The contribution is not fully clear from the available text, but it may still be relevant.",
        "application": "The application may relate to the selected research profile.",
        "limitation": "A likely limitation is that more validation may be needed to assess real-world significance.",
        "why_read": "It may provide a useful idea, method, or comparison point for future research.",
        "relevance_score": 0
    }

    for key, default_value in defaults.items():
        if key not in data or data.get(key) in [None, "", "N/A", "n/a"]:
            data[key] = default_value

    try:
        data["relevance_score"] = float(data.get("relevance_score", 0) or 0)
    except (TypeError, ValueError):
        data["relevance_score"] = 0

    data["raw_output"] = text
    return data


# =========================
# Notion
# =========================
def already_exists_by_title_or_doi(title, doi=""):
    query_filter = {
        "or": [
            {
                "property": "Title",
                "title": {"equals": title}
            }
        ]
    }

    if doi:
        query_filter["or"].append(
            {
                "property": "DOI",
                "rich_text": {"equals": doi}
            }
        )

    response = notion.data_sources.query(
        data_source_id=NOTION_DATA_SOURCE_ID,
        filter=query_filter
    )

    return len(response.get("results", [])) > 0


def add_to_notion(data, paper_id, metadata):
    """
    This function assumes your Notion database has these properties:
    Title, Journal, Year, DOI, PMID, Material, Fabrication, Mechanism,
    Innovation, Application, Limitation, AI Summary, Relevance Score, Source.

    For the generic version, Material stores 'field', and Fabrication stores 'method'.
    """
    notion.pages.create(
        parent={"data_source_id": NOTION_DATA_SOURCE_ID},
        properties={
            "Title": {
                "title": [{"text": {"content": safe_text(metadata.get("title") or data.get("title") or "Untitled")}}]
            },
            "Journal": {
                "rich_text": [{"text": {"content": safe_text(metadata.get("journal"))}}]
            },
            "Year": {
                "number": metadata.get("year")
            },
            "DOI": {
                "rich_text": [{"text": {"content": safe_text(metadata.get("doi"))}}]
            },
            "PMID": {
                "rich_text": [{"text": {"content": safe_text(paper_id)}}]
            },
            "Material": {
                "rich_text": [{"text": {"content": safe_text(data.get("field"))}}]
            },
            "Fabrication": {
                "rich_text": [{"text": {"content": safe_text(data.get("method"))}}]
            },
            "Mechanism": {
                "rich_text": [{"text": {"content": safe_text(data.get("mechanism"))}}]
            },
            "Innovation": {
                "rich_text": [{"text": {"content": safe_text(data.get("innovation"))}}]
            },
            "Application": {
                "rich_text": [{"text": {"content": safe_text(data.get("application"))}}]
            },
            "Limitation": {
                "rich_text": [{"text": {"content": safe_text(data.get("limitation"))}}]
            },
            "AI Summary": {
                "rich_text": [{"text": {"content": safe_text(
                    data.get("raw_output")
                    or (
                        f"Hook: {data.get('hook', '')}\n"
                        f"Innovation: {data.get('innovation', '')}\n"
                        f"Mechanism: {data.get('mechanism', '')}\n"
                        f"Why read: {data.get('why_read', '')}"
                    )
                )}}]
            },
            "Relevance Score": {
                "number": float(data.get("relevance_score", 0) or 0)
            },
            "Source": {
                "url": metadata.get("url") or None
            }
        }
    )


# =========================
# Telegram
# =========================
def send_telegram_message(message):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("Telegram token/chat_id not found; skipped Telegram message.")
        return

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message[:3900],
        "disable_web_page_preview": True
    }

    response = requests.post(url, data=payload, timeout=20)
    print("Telegram status:", response.status_code)
    response.raise_for_status()


# =========================
# Main pipeline
# =========================
def main():
    papers, paper_mode, query = search_openalex()

    for paper in papers:
        print("=" * 80)

        try:
            metadata = get_openalex_metadata(paper)

            paper_id = metadata["paper_id"]
            title = metadata["title"]
            abstract = metadata["abstract"]
            journal = metadata["journal"]
            year = metadata["year"]
            doi = metadata["doi"]
            url = metadata["url"]
            citation_count = metadata["citation_count"]

            print("Processing:", title)
            print("Journal:", journal)

            if already_exists_by_title_or_doi(title, doi):
                print("Skipped: already exists")
                continue

            if not abstract:
                print("OpenAlex missing abstract, trying Semantic Scholar...")
                abstract = get_semantic_scholar_abstract(title)
                time.sleep(1)

                if not abstract:
                    print("Still no abstract, using title only")
                    abstract = title

            data = analyse_with_gpt(abstract, paper_mode, query)

            print("GPT analysed")
            print("GPT data:", json.dumps(data, ensure_ascii=False)[:1200])

            add_to_notion(data, paper_id, metadata)
            print("Added to Notion")

            telegram_message = f"""
🧠 {PROJECT_NAME}

🎯 Why this may be worth reading:
{data.get("hook", "No hook generated.")}

📌 Paper:
{title}

📚 Journal:
{journal} ({year})

🔥 Key contribution:
{data.get("innovation", "No innovation summary generated.")}

⚙️ Core argument / idea:
{data.get("mechanism", "No mechanism summary generated.")}

🧪 Field / method:
{data.get("field", "No field summary generated.")}
{data.get("method", "")}

💡 Research inspiration:
{data.get("why_read", data.get("application", "No research inspiration generated."))}

⚠️ Limitation:
{data.get("limitation", "No limitation summary generated.")}

⭐ Relevance score:
{data.get("relevance_score", 0)}

📎 Details:
Mode: {paper_mode}
Query: {query}
Citations: {citation_count}
DOI: {doi or "No DOI found"}

🔗 Source:
{url or "No URL found"}
"""

            send_telegram_message(telegram_message)
            print("Telegram sent")
            time.sleep(2)

        except Exception as e:
            print("ERROR")
            print(e)
            continue


if __name__ == "__main__":
    main()
