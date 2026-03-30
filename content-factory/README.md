# IG Carousel Factory

Generate Instagram carousel images from JSON data using HTML templates, featuring an **Autonomous Experimentation Engine** that learns from performance metrics.

---

## Autonomous Experimentation Engine

The factory now includes a closed-loop growth system that automatically analyzes past performance and generates new, optimized content daily.

### How it Works
The `agent.py` script (powered by OpenCode) orchestrates a continuous loop:
1. **Measure:** Reads latest metrics from `results/results.json`.
2. **Learn:** Updates `memory/memory.json` and documents findings in `memory/knowledge.md`.
3. **Generate:** Decides on a "Safe" post and an "Experiment" post based on history.
4. **Render:** Automatically triggers the Node.js generator to create the final PNGs.

### Quick Start (Agent Mode)
1. **Feed Metrics:** Place your latest post statistics in `results/results.json`:
   ```json
   { "exp_005": { "views": 3200, "likes": 180, "saves": 40 } }
   ```
2. **Run the Agent:**
   ```bash
   python agent.py
   ```
3. **Check Outputs:** Your new carousel slides will be in `output/` and the system's "Learnings" updated in `memory/knowledge.md`.

---

## Manual Generation

If you want to bypass the AI agent and render your own JSON:

### 1. Setup
```bash
npm install
```

### 2. Run the Generator
```bash
node generate.js <yourfile.json> -t <template_name>
```

### 3. Templates
| Template | Description |
|----------|-------------|
| `minimal-light` | Black text on white background (default) |
| `minimal-dark` | White text on black background |
| `brutalist-bold` | Colorful geometric high-contrast design |

---

## System Architecture

| File/Folder | Purpose |
|-------------|---------|
| `agent.py` | The autonomous agent orchestrator (Python) |
| `generate.js` | The HTML-to-PNG renderer (Node.js/Puppeteer) |
| `memory/` | **Memory:** `memory.json` (History) and `knowledge.md` (Strategy) |
| `results/` | **Analytics:** Feed for latest post metrics |
| `input/` | JSON content for carousels |
| `templates/` | HTML/CSS templates for designs |
| `output/` | Rendered PNG folders |

---

## Custom Templates
Add a new `.html` file in `templates/`. 
**Placeholders available:**
- `{{slide_number}}`
- `{{heading}}`
- `{{subheading}}`
- `{{paragraph}}`

All slides are rendered at **1080x1080px**.
