# zipBoard Documentation Audit & Gap Detection System

## 1. Project Overview
This project automates the cataloging of zipBoard's help center and uses an LLM (OpenAI GPT-4o-mini) to detect documentation gaps. It acts as an intelligent "Librarian," ensuring the documentation inventory is always up to date and self-auditing for missing topics.

## 2. Workflow Diagram
The system follows a modular extraction-transform-load (ETL) pattern:

```mermaid
graph TD
    subgraph Trigger
    A[Scheduler / Cron Job] -->|Triggers main.py| B(Change Detection Logic)
    end

    subgraph Extraction
    B -->|Fetch Live Site| C{zipBoard Help Center}
    C -->|Return HTML & Metadata| D[Scraper Module]
    end

    subgraph Intelligence
    D -->|Extract Text Snippets| E[Data Enrichment]
    E -->|Batch Request 10 arts/call| F[OpenAI GPT-4o-mini]
    F -->|Identify Topics & Local Gaps| G[Enriched Catalog]
    end

    subgraph Reporting
    G -->|Update Excel| H[(zipboard_catalog.xlsx)]
    H -->|Analyze Global Context| I[Gap Analysis Module]
    I -->|Detect Strategic Gaps| J[(gap_analysis_report.xlsx)]
    end
