# deepresearch-gradio

**DeepResearch-Gradio** is an interactive web application for generating in-depth real estate market research reports using the Tongyi DeepResearch model. It employs Python, Gradio, and Ollama for a fully local, secure, and extensible analysis pipeline.

## Features

- **Agentic Research**: Multi-iteration web search guided by AI-generated queries  
- **Data Analysis**: Extraction of price data, trend sentiment, district comparisons  
- **Report Generation**: Structured Markdown reports with sources and charts  
- **Local Deployment**: Runs entirely on local infrastructure via Ollama  
- **User-Friendly UI**: Gradio interface with progress updates and sample topics  

## Project Structure

```
deepresearch-gradio/
├── app.py                 # Main Gradio application
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── .gitignore             # Git ignore rules
├── deepresearch/          # Core research modules
│   ├── agent.py           # Research agent orchestrator
│   ├── web_search.py      # Web search utilities
│   ├── analyzer.py        # Data extractor & analyzer
│   └── report_generator.py # Markdown report generator
├── templates/             # Report templates
├── data/                  # Data cache directory
└── outputs/               # Generated reports & raw data
```

## Installation

1. Clone the repository  
2. Create and activate a Conda environment with Python 3.11  
   ```bash
   conda create -n deepresearch-gradio python=3.11
   conda activate deepresearch-gradio
   ```
3. Install dependencies  
   ```bash
   pip install -r requirements.txt
   ```
4. Pull the DeepResearch model in Ollama  
   ```bash
   ollama pull deepresearch-30b-q6k
   ```

## Configuration

Create a `.env` file at the project root (optional):

```env
OLLAMA_API=http://localhost:11434
OLLAMA_MODEL=deepresearch-30b-q6k
SEARCH_API=duckduckgo
MAX_RESEARCH_ITERATIONS=5
MAX_SOURCES_PER_QUERY=5
DEEPRESEARCH_LOGLEVEL=INFO
```

## Usage

Run the application:

```bash
python app.py
```

Open your browser at `http://localhost:7860`, enter a topic (e.g., “Shanghai 2026 real estate report”), and click **Start Deep Research**. The AI will perform multi-iteration searches, analyze findings, and generate a detailed Markdown report.

## License

This project is licensed under the MIT License.```