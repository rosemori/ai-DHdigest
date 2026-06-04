# AI Research Scout

A configurable, autonomous AI-powered literature scouting system for researchers in any field.

The project searches scientific papers, analyzes them with GPT, sends engaging Telegram summaries, and archives results into a Notion database. Different fields can be supported by changing a keyword profile JSON file, without editing the main Python pipeline.

## Why this exists

Researchers are overwhelmed by the speed and volume of scientific literature. Traditional recommendation systems often rely on citations, journal prestige, or broad keyword matching, which can miss early, unusual, or interdisciplinary ideas.

AI Research Scout is designed as a lightweight personal research agent that continuously searches, filters, analyzes, and delivers potentially interesting scientific papers into a daily research workflow.

## What it does

- Searches papers from OpenAlex
- Uses Semantic Scholar as an abstract fallback
- Analyzes papers with OpenAI GPT
- Generates concise research-scout style summaries
- Sends Telegram notifications
- Archives results into Notion
- Runs locally or in the cloud with Railway cron jobs
- Supports any research field using editable keyword JSON files

## How the keyword system works

The core pipeline is generic. Field-specific search topics are stored in separate JSON files.

Example files:

- `keywords_biomaterials.json` — biomaterials, smart materials, ECM, electrospinning, bioelectric systems
- `keywords_general_science.json` — general AI-for-science and interdisciplinary research topics

You can create your own file, for example:

- `keywords_cancer_research.json`
- `keywords_civil_engineering.json`
- `keywords_ai_education.json`
- `keywords_ophthalmology.json`

Then choose it using:

```env
KEYWORD_FILE=keywords_biomaterials.json
```

## Architecture

```text
Keyword JSON profile
        ↓
OpenAlex / Semantic Scholar
        ↓
GPT analysis
        ↓
Research relevance filtering
      ↙   ↘
 Telegram  Notion
        ↓
Railway cloud cron job
```

## Example Telegram output

```text
🧠 AI Research Scout

🎯 Why this may be worth reading:
This paper introduces a potentially useful mechanism that may inspire future research in the selected field.

🔥 What is exciting:
The system identifies a novel strategy, method, or research direction that may be overlooked by citation-based recommendation systems.

💡 Research inspiration:
The paper may provide a design principle, method, or comparison point for future work.
```

## Project files

```text
main.py                         Core literature scouting pipeline
keywords_biomaterials.json       Example profile for biomaterials and smart materials
keywords_general_science.json    Example profile for general scientific discovery
requirements.txt                 Python dependencies
Procfile                         Railway process definition
.gitignore                       Keeps secrets and local files out of GitHub
```

## Quick start

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO
```

Create and activate a virtual environment:

```bash
python -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```env
OPENAI_API_KEY=
SEMANTIC_SCHOLAR_API_KEY=
NOTION_TOKEN=
NOTION_DATABASE_ID=
NOTION_DATA_SOURCE_ID=
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
KEYWORD_FILE=keywords_biomaterials.json
```

Run locally:

```bash
python main.py
```

## Railway deployment

1. Push the project to GitHub.
2. Create a Railway project from the GitHub repository.
3. Add the same environment variables in Railway Variables.
4. Add a cron schedule such as:

```text
30 12 * * *
```

This example runs daily at 12:30 UTC.

## Customizing for another field

Copy an existing keyword file:

```bash
cp keywords_general_science.json keywords_my_field.json
```

Edit:

- `project_name`
- `field_description`
- `interest_profile`
- `research_topics`
- `review_topics`

Then set:

```env
KEYWORD_FILE=keywords_my_field.json
```

## Future directions

- Multiple user profiles
- WeChat / enterprise WeCom push support
- Novelty score
- Hidden gem detection
- Weekly research digest
- Figure and graphical abstract analysis
- Citation graph expansion
- Research idea generation
- Web dashboard

## Safety note

Never commit your `.env` file or API keys to GitHub. Keep secrets in local environment variables or Railway Variables.
