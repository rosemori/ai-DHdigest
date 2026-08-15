# Codex automation configuration

The local Codex automation is named **Weekly DH Research Digest**.

- Schedule: Saturday at 8:00 a.m. America/Toronto
- Project: the `DHnotes` Obsidian vault
- Digest folder: `DH Research Digests/`
- Index: `DH Research Digests/Index.md`
- Ordering: newest digest first
- Coverage: up to 12 verified Digital Humanities articles published during the previous seven days
- Deduplication: DOI, then canonical URL, then normalized title

Each article entry contains:

- a verified APA 7 citation
- a DOI or canonical publisher link
- a faithful paraphrase of the available abstract
- a one-to-three-sentence summary of the key points and significance

The index receives one row per digest immediately below its table header, preserving reverse chronological order. A same-day rerun updates the existing digest and index row instead of creating duplicates.

The Codex automation runs locally because a cloud Railway process cannot write directly to a private Obsidian vault on a Mac. The repository's Python pipeline remains available for Notion and Telegram delivery.
