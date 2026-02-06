# zipBoard Documentation Audit & Gap Detection System

## 1. Project Overview
This project automates the cataloging of zipBoard's help center and uses an LLM (OpenAI GPT-4o-mini) to detect documentation gaps. It acts as an intelligent "Librarian," ensuring the documentation inventory is always up to date and self-auditing for missing topics.

## 2. Workflow Diagram
The system follows a modular extraction-transform-load (ETL) pattern:

```mermaid
graph TD
    A[Trigger: Schedule/Manual] -->|Run main.py| B(Scraper Module)
    B -->|Fetch HTML| C{zipBoard Help Center}
    C -->|Return Articles| B
    B -->|Raw Data + Text Snippets| D[Enrichment Module]
    D -->|Batch Request (10 arts/call)| E[OpenAI GPT-4o-mini]
    E -->|Return Topics & Gaps| F[Data Merger]
    F -->|Save| G[(zipboard_catalog.xlsx)]
    G -->|Global Context| H[Gap Analysis Module]
    H -->|Analyze Full Library| E
    E -->|Return Strategic Gaps| I[(gap_analysis_report.xlsx)]