# AI Research Scout

A configurable, autonomous AI-powered literature scouting system for researchers in any field.

AI Research Scout searches scientific papers, analyzes them with GPT, sends engaging Telegram summaries, and archives results into a Notion database. Users can customize the research field by editing a single `keywords.json` file, without changing the main Python pipeline.

This fork is configured for Digital Humanities. Its separate local Codex workflow writes a weekly digest to an Obsidian vault; see [`CODEX_AUTOMATION.md`](CODEX_AUTOMATION.md). The Python/Railway pipeline described below continues to use Notion and Telegram.

## Why this exists

Researchers are overwhelmed by the speed and volume of scientific literature. Traditional recommendation systems often rely on citations, journal prestige, or broad keyword matching, which can miss early, unusual, or interdisciplinary ideas.

AI Research Scout is designed as a lightweight personal research agent that continuously searches, filters, analyzes, and delivers potentially interesting scientific papers into a daily research workflow.

## What it does

* Searches papers from OpenAlex
* Uses Semantic Scholar as an abstract fallback
* Analyzes papers with OpenAI GPT
* Generates concise research-scout style summaries
* Sends Telegram notifications
* Archives results into Notion
* Runs locally or in the cloud with Railway cron jobs
* Supports any research field through `keywords.json`

## How the keyword system works

The core pipeline is generic. Field-specific search topics are stored in:

```text
keywords.json
```

To customize the bot for your own field, edit this file.

Example fields you could configure:

* cancer research
* civil engineering
* AI education
* ophthalmology
* robotics
* materials science
* neuroscience
* climate science

## How to add or edit keywords

Open:

```text
keywords.json
```

You will see sections such as:

```json
{
  "project_name": "AI Research Scout",
  "field_description": "A configurable research discovery profile.",
  "interest_profile": "Find emerging, interdisciplinary, and high-potential research papers.",
  "research_topics": [
    "AI for science",
    "scientific discovery",
    "smart materials",
    "robotics"
  ],
  "review_topics": [
    "review AI for science",
    "review scientific discovery"
  ]
}
```

### Add research keywords

Add new search terms into:

```json
"research_topics": [
  "your topic here"
]
```

For example:

```json
"research_topics": [
  "brain computer interface",
  "digital twin",
  "quantum computing",
  "soft robotics",
  "synthetic biology"
]
```

### Add review keywords

Add review-style terms into:

```json
"review_topics": [
  "review your topic here"
]
```

For example:

```json
"review_topics": [
  "review brain computer interface",
  "review digital twin",
  "review synthetic biology"
]
```

## Project files

```text
main.py              Core literature scouting pipeline
keywords.json        Editable research keyword profile
requirements.txt     Python dependencies
Procfile             Railway process definition
.gitignore           Keeps secrets and local files out of GitHub
README.md            Project documentation
```

## Architecture

```text
keywords.json
     ↓
OpenAlex / Semantic Scholar
     ↓
GPT analysis
     ↓
Research relevance filtering
   ↙        ↘
Telegram   Notion
     ↓
Railway cloud cron job
```

## Example Telegram output

```text
AI Research Scout

Why this may be worth reading:
This paper introduces a potentially useful mechanism that may inspire future research in the selected field.

What is exciting:
The system identifies a novel strategy, method, or research direction that may be overlooked by citation-based recommendation systems.

Research inspiration:
The paper may provide a design principle, method, or comparison point for future work.
```

## Quick start

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/ai-research-scout.git
cd ai-research-scout
```

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
python3 -m pip install -r requirements.txt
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
KEYWORD_FILE=keywords.json
```

Run locally:

```bash
python3 main.py
```

## Railway deployment

1. Push the project to GitHub.
2. Create a Railway project from the GitHub repository.
3. Add the same environment variables in Railway Variables.
4. Set the cron command:

```bash
python3 main.py
```

5. Add a cron schedule, for example:

```text
30 12 * * *
```

This example runs daily at 12:30 UTC.

## Customizing for another field

To adapt the scout to another field, only edit:

```text
keywords.json
```

Recommended fields to edit:

* `project_name`
* `field_description`
* `interest_profile`
* `research_topics`
* `review_topics`

You do not need to edit `main.py` unless you want to change the pipeline logic.

## Safety note

Never commit your `.env` file or API keys to GitHub. Keep secrets in local environment variables or Railway Variables.

Your `.gitignore` should include:

```gitignore
.env
venv/
__pycache__/
*.pyc
.DS_Store
output.log
error.log
```

## Future directions

* Multiple user profiles
* WeChat / enterprise WeCom push support
* Novelty score
* Hidden gem detection
* Weekly research digest
* Figure and graphical abstract analysis
* Citation graph expansion
* Research idea generation
* Web dashboard
