import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """项目配置类"""
    
    # Ollama 配置
    OLLAMA_API = os.environ.get("OLLAMA_API", "http://localhost:11434")
    DEFAULT_MODEL = os.environ.get("OLLAMA_MODEL", "deepresearch-30b-q6k")
    
    # 搜索引擎配置
    SEARCH_API = os.environ.get("SEARCH_API", "duckduckgo")  # 或 'tavily', 'perplexity'
    TAVILY_API_KEY = os.environ.get("TAVILY_API_KEY", "")
    PERPLEXITY_API_KEY = os.environ.get("PERPLEXITY_API_KEY", "")
    
    # 项目配置
    MAX_RESEARCH_ITERATIONS = int(os.environ.get("MAX_RESEARCH_ITERATIONS", "5"))
    MAX_SOURCES_PER_QUERY = int(os.environ.get("MAX_SOURCES_PER_QUERY", "5"))
    REPORT_OUTPUT_DIR = os.environ.get("REPORT_OUTPUT_DIR", "./outputs/reports")
    CACHE_DIR = os.environ.get("CACHE_DIR", "./data/cache")
    
    # 日志配置
    LOG_LEVEL = os.environ.get("DEEPRESEARCH_LOGLEVEL", "INFO").upper()
