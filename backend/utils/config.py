import os
import logging
from typing import Dict, Any, Optional
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration utility for managing API keys and settings"""
    
    def __init__(self):
        # Load API keys from environment variables
        self.api_keys = {
            "groq": os.getenv("GROQ_API_KEY", ""),
            "openrouter": os.getenv("OPENROUTER_API_KEY", ""),
            "nvidia": os.getenv("NVIDIA_API_KEY", ""),
            "together": os.getenv("TOGETHER_API_KEY", ""),
            "huggingface": os.getenv("HUGGINGFACE_API_KEY", ""),
            "replicate": os.getenv("REPLICATE_API_KEY", ""),
            "cohere": os.getenv("COHERE_API_KEY", ""),
            "google": os.getenv("GOOGLE_API_KEY", ""),
            "tavily": os.getenv("TAVILY_API_KEY", ""),
        }
        
        # Load database URLs from environment variables
        self.database_urls = {
            "postgres": os.getenv("POSTGRES_URL", ""),
            "chroma": os.getenv("CHROMA_PATH", "./chroma_db"),
            "redis": os.getenv("REDIS_URL", "redis://localhost:6379/0"),
        }
        
        # Load model configurations
        self.models = {
            "groq": {
                "llama3-8b": "llama3-8b-8192",
                "llama3-70b": "llama3-70b-8192",
                "mixtral": "mixtral-8x7b-32768",
                "gemma": "gemma-7b-it"
            },
            "openrouter": {
                "default": "openai/gpt-3.5-turbo",
                "free": "mistralai/mistral-7b-instruct:free"
            },
            "nvidia": {
                "llama3": "meta/llama3-8b-instruct",
                "mixtral": "mistralai/mixtral-8x7b-instruct-v0.1"
            },
            "together": {
                "llama3": "meta-llama/Llama-3-8b-chat-hf",
                "yi": "01-ai/Yi-1.5-9B-Chat"
            },
            "huggingface": {
                "embedding": "sentence-transformers/all-MiniLM-L6-v2",
                "llm": "mistralai/Mistral-7B-Instruct-v0.2"
            },
            "replicate": {
                "llama3": "meta/llama-3-8b-instruct:dd2c4914071e25018aaad3698c4d4a9ca4e0cacb"
            },
            "cohere": {
                "command": "command",
                "embed": "embed"
            },
            "google": {
                "gemini-pro": "gemini-pro"
            }
        }
        
        # Load rate limits
        self.rate_limits = {
            "groq": {
                "requests_per_minute": 60,
                "tokens_per_minute": 100000
            },
            "openrouter": {
                "requests_per_minute": 10,
                "tokens_per_minute": 20000
            },
            "nvidia": {
                "requests_per_minute": 10,
                "tokens_per_minute": 20000
            },
            "together": {
                "requests_per_minute": 10,
                "tokens_per_minute": 20000
            },
            "huggingface": {
                "requests_per_minute": 10,
                "tokens_per_minute": 20000
            },
            "replicate": {
                "requests_per_minute": 10,
                "tokens_per_minute": 20000
            },
            "cohere": {
                "requests_per_minute": 10,
                "tokens_per_minute": 20000
            },
            "google": {
                "requests_per_minute": 10,
                "tokens_per_minute": 20000
            }
        }
        
        # Load other settings
        self.settings = {
            "upload_dir": os.getenv("UPLOAD_DIR", "uploads"),
            "cache_dir": os.getenv("CACHE_DIR", "cache"),
            "log_level": os.getenv("LOG_LEVEL", "INFO"),
            "enable_local_models": os.getenv("ENABLE_LOCAL_MODELS", "false").lower() == "true",
            "local_model_path": os.getenv("LOCAL_MODEL_PATH", "models"),
            "max_upload_size": int(os.getenv("MAX_UPLOAD_SIZE", "10485760")),  # 10 MB
            "max_concurrent_tasks": int(os.getenv("MAX_CONCURRENT_TASKS", "5")),
            "task_timeout": int(os.getenv("TASK_TIMEOUT", "300")),  # 5 minutes
            "cors_origins": os.getenv("CORS_ORIGINS", "*").split(","),
            "debug": os.getenv("DEBUG", "false").lower() == "true"
        }
        
        # Create directories if they don't exist
        os.makedirs(self.settings["upload_dir"], exist_ok=True)
        os.makedirs(self.settings["cache_dir"], exist_ok=True)
        
        # Configure logging
        logging.basicConfig(
            level=getattr(logging, self.settings["log_level"]),
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
    
    def get_api_key(self, provider: str) -> str:
        """Get the API key for a provider"""
        return self.api_keys.get(provider, "")
    
    def get_database_url(self, database: str) -> str:
        """Get the URL for a database"""
        return self.database_urls.get(database, "")
    
    def get_model(self, provider: str, model_type: str = "default") -> str:
        """Get the model ID for a provider and model type"""
        provider_models = self.models.get(provider, {})
        return provider_models.get(model_type, "")
    
    def get_rate_limit(self, provider: str) -> Dict[str, int]:
        """Get the rate limit for a provider"""
        return self.rate_limits.get(provider, {"requests_per_minute": 10, "tokens_per_minute": 20000})
    
    def get_setting(self, setting: str) -> Any:
        """Get a setting value"""
        return self.settings.get(setting)
    
    def is_provider_configured(self, provider: str) -> bool:
        """Check if a provider is configured with a valid API key"""
        return bool(self.get_api_key(provider))
    
    def get_available_providers(self) -> Dict[str, bool]:
        """Get a dictionary of available providers and their status"""
        return {
            provider: self.is_provider_configured(provider)
            for provider in self.api_keys.keys()
        }
    
    def get_provider_for_task(self, task_type: str, complexity: str = "medium") -> str:
        """Get the best provider for a specific task type and complexity"""
        # Define provider preferences for different task types and complexities
        provider_preferences = {
            "summarization": {
                "low": ["groq", "together", "nvidia", "cohere", "google"],
                "medium": ["groq", "together", "nvidia", "cohere", "google"],
                "high": ["groq", "together", "nvidia", "cohere", "google"]
            },
            "analysis": {
                "low": ["groq", "together", "nvidia", "cohere", "google"],
                "medium": ["groq", "together", "nvidia", "cohere", "google"],
                "high": ["groq", "together", "nvidia", "cohere", "google"]
            },
            "code": {
                "low": ["groq", "together", "nvidia", "cohere", "google"],
                "medium": ["groq", "together", "nvidia", "cohere", "google"],
                "high": ["groq", "together", "nvidia", "cohere", "google"]
            },
            "embedding": {
                "low": ["huggingface", "cohere", "together"],
                "medium": ["huggingface", "cohere", "together"],
                "high": ["huggingface", "cohere", "together"]
            },
            "orchestration": {
                "low": ["groq", "together", "nvidia", "cohere", "google"],
                "medium": ["groq", "together", "nvidia", "cohere", "google"],
                "high": ["groq", "together", "nvidia", "cohere", "google"]
            },
            "research": {
                "low": ["groq", "together", "nvidia", "cohere", "google"],
                "medium": ["groq", "together", "nvidia", "cohere", "google"],
                "high": ["groq", "together", "nvidia", "cohere", "google"]
            }
        }
        
        # Get the provider preferences for the task type and complexity
        task_preferences = provider_preferences.get(task_type, {}).get(complexity, [])
        
        # If no specific preferences are defined, use a default order
        if not task_preferences:
            task_preferences = ["groq", "together", "nvidia", "cohere", "google", "huggingface", "replicate", "openrouter"]
        
        # Find the first available provider
        for provider in task_preferences:
            if self.is_provider_configured(provider):
                return provider
        
        # If no provider is available, return a default
        return "openrouter"  # OpenRouter has a free tier
    
    def get_model_for_task(self, provider: str, task_type: str, complexity: str = "medium") -> str:
        """Get the best model for a specific provider, task type, and complexity"""
        # Define model preferences for different providers, task types, and complexities
        model_preferences = {
            "groq": {
                "summarization": {
                    "low": "llama3-8b",
                    "medium": "llama3-8b",
                    "high": "llama3-70b"
                },
                "analysis": {
                    "low": "llama3-8b",
                    "medium": "llama3-8b",
                    "high": "llama3-70b"
                },
                "code": {
                    "low": "llama3-8b",
                    "medium": "llama3-8b",
                    "high": "llama3-70b"
                },
                "orchestration": {
                    "low": "llama3-8b",
                    "medium": "llama3-8b",
                    "high": "llama3-70b"
                },
                "research": {
                    "low": "llama3-8b",
                    "medium": "llama3-8b",
                    "high": "llama3-70b"
                }
            },
            "together": {
                "summarization": {
                    "low": "llama3",
                    "medium": "llama3",
                    "high": "llama3"
                },
                "analysis": {
                    "low": "llama3",
                    "medium": "llama3",
                    "high": "llama3"
                },
                "code": {
                    "low": "llama3",
                    "medium": "llama3",
                    "high": "llama3"
                },
                "embedding": {
                    "low": "embedding",
                    "medium": "embedding",
                    "high": "embedding"
                },
                "orchestration": {
                    "low": "llama3",
                    "medium": "llama3",
                    "high": "llama3"
                },
                "research": {
                    "low": "llama3",
                    "medium": "llama3",
                    "high": "llama3"
                }
            },
            "nvidia": {
                "summarization": {
                    "low": "llama3",
                    "medium": "llama3",
                    "high": "mixtral"
                },
                "analysis": {
                    "low": "llama3",
                    "medium": "llama3",
                    "high": "mixtral"
                },
                "code": {
                    "low": "llama3",
                    "medium": "llama3",
                    "high": "mixtral"
                },
                "orchestration": {
                    "low": "llama3",
                    "medium": "llama3",
                    "high": "mixtral"
                },
                "research": {
                    "low": "llama3",
                    "medium": "llama3",
                    "high": "mixtral"
                }
            },
            "cohere": {
                "summarization": {
                    "low": "command",
                    "medium": "command",
                    "high": "command"
                },
                "analysis": {
                    "low": "command",
                    "medium": "command",
                    "high": "command"
                },
                "code": {
                    "low": "command",
                    "medium": "command",
                    "high": "command"
                },
                "embedding": {
                    "low": "embed",
                    "medium": "embed",
                    "high": "embed"
                },
                "orchestration": {
                    "low": "command",
                    "medium": "command",
                    "high": "command"
                },
                "research": {
                    "low": "command",
                    "medium": "command",
                    "high": "command"
                }
            },
            "google": {
                "summarization": {
                    "low": "gemini-pro",
                    "medium": "gemini-pro",
                    "high": "gemini-pro"
                },
                "analysis": {
                    "low": "gemini-pro",
                    "medium": "gemini-pro",
                    "high": "gemini-pro"
                },
                "code": {
                    "low": "gemini-pro",
                    "medium": "gemini-pro",
                    "high": "gemini-pro"
                },
                "orchestration": {
                    "low": "gemini-pro",
                    "medium": "gemini-pro",
                    "high": "gemini-pro"
                },
                "research": {
                    "low": "gemini-pro",
                    "medium": "gemini-pro",
                    "high": "gemini-pro"
                }
            },
            "huggingface": {
                "embedding": {
                    "low": "embedding",
                    "medium": "embedding",
                    "high": "embedding"
                },
                "summarization": {
                    "low": "llm",
                    "medium": "llm",
                    "high": "llm"
                },
                "analysis": {
                    "low": "llm",
                    "medium": "llm",
                    "high": "llm"
                },
                "code": {
                    "low": "llm",
                    "medium": "llm",
                    "high": "llm"
                },
                "orchestration": {
                    "low": "llm",
                    "medium": "llm",
                    "high": "llm"
                },
                "research": {
                    "low": "llm",
                    "medium": "llm",
                    "high": "llm"
                }
            },
            "replicate": {
                "summarization": {
                    "low": "llama3",
                    "medium": "llama3",
                    "high": "llama3"
                },
                "analysis": {
                    "low": "llama3",
                    "medium": "llama3",
                    "high": "llama3"
                },
                "code": {
                    "low": "llama3",
                    "medium": "llama3",
                    "high": "llama3"
                },
                "orchestration": {
                    "low": "llama3",
                    "medium": "llama3",
                    "high": "llama3"
                },
                "research": {
                    "low": "llama3",
                    "medium": "llama3",
                    "high": "llama3"
                }
            },
            "openrouter": {
                "summarization": {
                    "low": "free",
                    "medium": "free",
                    "high": "default"
                },
                "analysis": {
                    "low": "free",
                    "medium": "free",
                    "high": "default"
                },
                "code": {
                    "low": "free",
                    "medium": "free",
                    "high": "default"
                },
                "orchestration": {
                    "low": "free",
                    "medium": "free",
                    "high": "default"
                },
                "research": {
                    "low": "free",
                    "medium": "free",
                    "high": "default"
                }
            }
        }
        
        # Get the model preferences for the provider, task type, and complexity
        provider_preferences = model_preferences.get(provider, {})
        task_preferences = provider_preferences.get(task_type, {})
        model_type = task_preferences.get(complexity, "")
        
        # If a specific model type is found, get the model ID
        if model_type:
            return self.get_model(provider, model_type)
        
        # If no specific model type is found, use a default model for the provider
        return self.get_model(provider)

# Create a singleton instance
config = Config()