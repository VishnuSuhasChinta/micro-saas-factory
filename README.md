# MicroSaaS Factory

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/release/python-3100/)
[![Node.js](https://img.shields.io/badge/node-18+-green.svg)](https://nodejs.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> An autonomous pipeline for identifying, validating, and building MicroSaaS products using AI and real-world user signals.

MicroSaaS Factory is a modular, AI-driven pipeline designed to accelerate digital product development. It systematically identifies high-intent pain points from public platforms (currently YouTube), leverages Large Language Models (LLMs) to architect solutions, and automatically generates standalone, conversion-optimized landing pages for rapid market validation.

## Table of Contents
- [Architecture](#architecture)
- [Current Status](#current-status)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
  - [M1: Data Ingestion](#m1-data-ingestion)
  - [M2: Signal Extraction](#m2-signal-extraction)
  - [M3: Ideation Engine](#m3-ideation-engine)
  - [M4: Asset Generation](#m4-asset-generation)
- [Project Structure](#project-structure)
- [Future Development](#future-development)

---

## Architecture

The system is decoupled into four distinct pipeline stages (M1 to M4), executed sequentially:

```mermaid
graph TD;
    A[YouTube API] -->|Raw Comments| B(M1 Scraper)
    B -->|Filtered JSON| C(M2 Extractor)
    C -->|Top Pain Points| D(M3 Ideator)
    D -->|SaaS Specifications| E(M4 Generator)
    E -->|HTML/CSS/JS Assets| F[Deployable Landing Page]
    
    style B fill:#3498db,stroke:#2980b9,stroke-width:2px,color:#fff
    style C fill:#9b59b6,stroke:#8e44ad,stroke-width:2px,color:#fff
    style D fill:#e67e22,stroke:#d35400,stroke-width:2px,color:#fff
    style E fill:#2ecc71,stroke:#27ae60,stroke-width:2px,color:#fff
```

## Current Status

The project is currently in the MVP (Minimum Viable Product) phase. The core automated pipeline from data scraping to landing page generation is fully functional.

### Functional Modules:
- **M1 Scraper:** Successfully ingest data from YouTube based on targeted search queries.
- **M2 Extractor:** Processes raw data to identify and rank discrete pain points using LLMs.
- **M3 Ideator:** Generates comprehensive startup ideas and technical specifications from validated problems.
- **M4 Generator:** Produces production-ready landing pages with optimized copy and waitlist integration.

---

## Prerequisites

Ensure the following environments are configured:
- **Python 3.10** or higher
- **Node.js 18.x** or higher (required for asset compilation)
- **OpenCode CLI** (utilized for local LLM agent orchestration)
- A valid **YouTube Data API v3 Key**

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Agentpqart1
   ```

2. **Initialize a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

The pipeline utilizes environment variables for API authentication and directory management.

1. **Setup environment variables**
   ```bash
   cp .env.example .env
   ```

2. **Configure `.env` with appropriate credentials**
   ```env
   YOUTUBE_API_KEY="your_api_key_here"
   OUTPUT_DIR="C:\Users\admin\OUTPUT_MS_factory"
   ```

*Note: Search queries and scraping parameters can be adjusted in `config.py`.*

## Usage

Each module must be executed sequentially, as it depends on the output of the previous step.

### M1: Data Ingestion
Searches YouTube for niche-relevant videos and extracts top-level comment threads, filtering for explicit pain signals.
```bash
python m1_scraper.py
```
*Output:* `m1_raw_comments.json`

### M2: Signal Extraction
Invokes the agentic engine to parse raw comments, extracting and ranking the most frequent software pain points.
```bash
python m2_extractor.py
```
*Output:* `m2_pain_points.json`

### M3: Ideation Engine
Architects distinct, fully-scoped MicroSaaS startup ideas based on the refined pain points.
```bash
python m3_ideator.py
```
*Output:* `m3_ideas.json`

### M4: Asset Generation
Select a generated idea to compile into a deployable landing page.
```bash
python m4_landing_pages.py
```
1. Select a concept from the interactive prompt (1-3).
2. The system generates optimized page copy and triggers `builder.js`.
3. Final web assets are generated and prepared for deployment.

## Project Structure

```text
.
├── config.py             # Global configuration and query definitions
├── m1_scraper.py         # YouTube scraping module
├── m2_extractor.py       # Pain point extraction agent
├── m3_ideator.py         # SaaS ideation agent
├── m4_landing_pages.py   # Code generation & build orchestrator
├── patch_html.py         # Utility for DOM manipulation during build
├── requirements.txt      # Python dependencies
└── landing-page-gen/     # Frontend asset generation logic
    ├── builder.js        # Node.js asset compiler
    └── landing-template/ # Base HTML/CSS templates
```

## Future Development

The following enhancements are planned for the next development phase:

### Feature Expansion
- **Multi-Source Ingestion:** Integration with Reddit, X (Twitter), and niche forums for broader signal capture.
- **Automated Distribution (M5):** AI-generated social media posts (Reddit/X) to drive traffic to landing pages.
- **Performance Analytics (M6):** Automated tracking of visit-to-signup conversion rates.
- **Full MVP Builder (M7/M8):** Autonomous generation of functional Next.js applications from the winning idea.

### Technical Improvements
- **Automated Deployment:** Native integration with Vercel/Netlify for instant live staging.
- **A/B Testing:** Automatic generation and deployment of multiple landing page variants to compare performance.
- **Advanced Market Analysis:** Competitive landscape and pricing strategy agents.

---
*Developed for autonomous product incubation.*
