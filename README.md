# Multi-Agent Market Research & Report Generator

- **Repository**: https://github.com/Rishkeshsoni/market-research-agent

A multi-agent system built with **CrewAI** that orchestrates specialized AI agents to conduct market research, analyze financial data, and generate professional PDF reports.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│              Manager LLM (GPT-4)                │
│          Hierarchical Process Control            │
├─────────────┬───────────────┬───────────────────┤
│  Researcher │   Analyst     │      Writer       │
│  Agent      │   Agent       │      Agent        │
│             │               │                   │
│ • Web Search│ • Pandas      │ • Report Writing  │
│ • Scraping  │ • Statistics  │ • Structuring     │
│ • Data      │ • Validation  │ • Formatting      │
│   Gathering │               │                   │
└─────────────┴───────────────┴───────────────────┘
                      │
                      ▼
              ┌───────────────┐
              │ PDF Compiler  │
              │ (ReportLab)   │
              └───────────────┘
```

### Agents

| Agent | Role | Responsibilities |
|-------|------|-----------------|
| **Lead Researcher** | Market Research Specialist | Searches the web, scrapes financial data, gathers company metrics |
| **Data Analyst** | Financial Data Analyst | Processes CSV data with Pandas, computes statistics, identifies trends |
| **Content Writer** | Technical Reports Writer | Synthesizes findings into a professional structured report |

## 📁 Project Structure

```
market-research-agent/
├── crew/
│   ├── __init__.py
│   ├── agents.py          # Agent definitions
│   ├── tasks.py           # Task definitions
│   ├── tools.py           # Custom tools (search, scrape, metrics)
│   └── crew.py            # Crew orchestration
├── tests/
│   ├── __init__.py
│   ├── test_tools.py      # Pandas analysis tests
│   └── test_pdf.py        # PDF compilation tests
├── data/
│   └── sample_metrics.csv # Sample financial dataset
├── output/
│   └── sample/            # Sample generated reports
├── main.py                # Entry point with CLI & benchmarking
├── pdf_compiler.py        # ReportLab PDF generator
├── requirements.txt       # Python dependencies
├── .env.example           # API key template
├── .gitignore
└── README.md
```

## 🚀 Installation & Setup

### Prerequisites

- Python 3.10+
- API keys for OpenAI and a search provider (SerperDev or Tavily)

### Steps

1. **Clone the repository:**

   ```bash
   git clone https://github.com/Rishkeshsoni/market-research-agent.git
   cd market-research-agent
   ```

2. **Create and activate a virtual environment:**

   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your API keys:

   ```env
   OPENAI_API_KEY=sk-your-openai-key
   SERPER_API_KEY=your-serper-key        # Option A
   TAVILY_API_KEY=tvly-your-tavily-key   # Option B (alternative)
   ```

## 💻 Usage

### Run the Market Research Agent

```bash
python main.py --query "Tech Sector Q3 Analysis"
```

### CLI Options

| Flag | Description | Default |
|------|-------------|---------|
| `--query` | Market research query (required) | — |
| `--output` | Output PDF file path | `output/market_report.pdf` |
| `--csv` | Path to financial metrics CSV | `data/sample_metrics.csv` |

### Example Commands

```bash
# Analyze a specific sector
python main.py --query "Tech Sector Q3 Analysis"

# Custom output path
python main.py --query "Healthcare Market Overview" --output "output/healthcare.pdf"

# Use a custom dataset
python main.py --query "Energy Sector" --csv "data/energy_metrics.csv"
```

## 🧪 Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test files
pytest tests/test_tools.py -v
pytest tests/test_pdf.py -v
```

### Test Coverage

- **`test_tools.py`** — Verifies Pandas financial metrics calculations against known expected values, handles edge cases (missing files, empty CSVs)
- **`test_pdf.py`** — Verifies PDF compilation succeeds, checks valid PDF headers, tests with metrics tables and special characters

## 📊 Benchmarking

Execution metrics are automatically logged to `benchmarks.json` after each run:

```json
{
  "query": "Tech Sector Q3 Analysis",
  "started_at": "2024-01-15T10:30:00Z",
  "tasks": [
    {
      "task": "CrewAI Hierarchical Crew Execution",
      "status": "success",
      "duration_seconds": 45.23
    },
    {
      "task": "Financial Metrics Computation",
      "status": "success",
      "duration_seconds": 0.12
    },
    {
      "task": "PDF Report Compilation",
      "status": "success",
      "duration_seconds": 1.45
    }
  ],
  "total_duration_seconds": 46.80,
  "routing_history": ["Manager → Researcher → Analyst → Writer"]
}
```

## 📄 Output

After a successful run, the following files are generated:

| File | Description |
|------|-------------|
| `output/market_report.pdf` | Styled A4 PDF with header, tables, and page numbers |
| `output/market_report.md` | Raw Markdown version of the report |
| `benchmarks.json` | Execution timing and routing metrics |

## 🔧 Technical Details

### Custom Tools

| Tool | Description |
|------|-------------|
| `web_search_tool` | Searches via SerperDev or Tavily API |
| `scrape_webpage_tool` | Extracts text from web pages with BeautifulSoup |
| `calculate_financial_metrics` | Pandas-based CSV statistical analysis |

### PDF Features

- Professional header banner with query and timestamp
- Styled section headings and body text
- Tabular rendering of Pandas summary statistics
- Automatic page numbering and footer notes
- A4 page format with proper margins

## 📝 License

This project is for educational and assessment purposes.
