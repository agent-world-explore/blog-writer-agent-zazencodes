"""Application configuration loaded from environment."""
import os
from dotenv import load_dotenv

load_dotenv()

# Ollama
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama").lower()
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
OLLAMA_TEMPERATURE = float(os.getenv("OLLAMA_TEMPERATURE", "0.7"))
OLLAMA_NUM_CTX = int(os.getenv("OLLAMA_NUM_CTX", "4096"))
OLLAMA_NUM_GPU = os.getenv("OLLAMA_NUM_GPU", "").strip()
OLLAMA_KEEP_ALIVE = os.getenv("OLLAMA_KEEP_ALIVE", "5m")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "http://localhost:1234/v1")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "not-needed")

# Research
MAX_SEARCH_RESULTS = int(os.getenv("MAX_SEARCH_RESULTS", "5"))
MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH", "6000"))
MAX_RESEARCH_CONTEXT_CHARS = int(os.getenv("MAX_RESEARCH_CONTEXT_CHARS", "12000"))
RESEARCH_PROVIDER = os.getenv("RESEARCH_PROVIDER", "duckduckgo")

# Editor
MAX_REVISIONS = int(os.getenv("MAX_REVISIONS", "3"))
MIN_EDITOR_SCORE = int(os.getenv("MIN_EDITOR_SCORE", "7"))
MAX_EDITOR_ARTICLE_CHARS = int(os.getenv("MAX_EDITOR_ARTICLE_CHARS", "16000"))

# GitHub
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
GITHUB_REPO = os.getenv("GITHUB_REPO", "")
GITHUB_BRANCH = os.getenv("GITHUB_BRANCH", "main")
GITHUB_CONTENT_PATH = os.getenv("GITHUB_CONTENT_PATH", "posts")
GITHUB_AUTHOR_NAME = os.getenv("GITHUB_AUTHOR_NAME", "Blog Bot")
GITHUB_AUTHOR_EMAIL = os.getenv("GITHUB_AUTHOR_EMAIL", "bot@example.com")

# Workflow
HUMAN_IN_THE_LOOP = os.getenv("HUMAN_IN_THE_LOOP", "true").lower() == "true"
