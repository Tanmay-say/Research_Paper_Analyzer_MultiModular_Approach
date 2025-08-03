import logging
from typing import Dict, List, Any, Optional, Tuple
import random
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class UsageTracker:
    """Tracks API usage to prevent exceeding rate limits"""
    
    def __init__(self):
        self.usage = {}
        self.reset_times = {}
    
    def record_usage(self, provider: str, count: int = 1):
        """Record usage for a provider"""
        now = datetime.now()
        
        if provider not in self.usage:
            self.usage[provider] = 0
            # Default reset time is 1 hour from now
            self.reset_times[provider] = now + timedelta(hours=1)
        
        # Check if we need to reset the counter
        if now >= self.reset_times[provider]:
            self.usage[provider] = 0
            # Set next reset time based on provider
            if provider in ["groq", "google", "huggingface"]:
                # These have per-minute rate limits
                self.reset_times[provider] = now + timedelta(minutes=1)
            else:
                # These have daily limits
                self.reset_times[provider] = now + timedelta(days=1)
        
        self.usage[provider] += count
    
    def get_usage(self, provider: str) -> int:
        """Get current usage for a provider"""
        now = datetime.now()
        
        if provider not in self.usage:
            return 0
        
        # Check if we need to reset the counter
        if now >= self.reset_times[provider]:
            self.usage[provider] = 0
            # Update reset time
            if provider in ["groq", "google", "huggingface"]:
                self.reset_times[provider] = now + timedelta(minutes=1)
            else:
                self.reset_times[provider] = now + timedelta(days=1)
        
        return self.usage[provider]
    
    def is_available(self, provider: str, limit: int) -> bool:
        """Check if a provider is available based on usage and limit"""
        return self.get_usage(provider) < limit

class ProviderBase:
    """Base class for all providers"""
    
    def __init__(self, name: str):
        self.name = name
    
    async def execute(self, prompt: str, **kwargs) -> str:
        """Execute a prompt using this provider"""
        raise NotImplementedError("Subclasses must implement execute()")
    
    def get_status(self) -> Dict[str, Any]:
        """Get the status of this provider"""
        raise NotImplementedError("Subclasses must implement get_status()")

class GroqProvider(ProviderBase):
    """Provider for Groq API"""
    
    def __init__(self, rate_limit: int = 30):
        super().__init__("groq")
        self.rate_limit = rate_limit
        self.models = {
            "mixtral-8x7b": {"context_length": 32768, "best_for": ["orchestration"]},
            "llama-3.1-70b": {"context_length": 8192, "best_for": ["analysis"]},
            "llama-3.1-8b": {"context_length": 8192, "best_for": ["summarization"]}
        }
    
    async def execute(self, prompt: str, model: str = "mixtral-8x7b", **kwargs) -> str:
        """Execute a prompt using Groq API"""
        try:
            # This would use the actual Groq API
            # For now, we'll just return a mock response
            logger.info(f"Executing prompt with Groq {model}")
            return f"Groq {model} response: {prompt[:50]}..."
        except Exception as e:
            logger.error(f"Error executing prompt with Groq: {e}")
            raise
    
    def get_status(self) -> Dict[str, Any]:
        """Get the status of this provider"""
        return {
            "name": self.name,
            "models": list(self.models.keys()),
            "rate_limit": self.rate_limit
        }

class NvidiaProvider(ProviderBase):
    """Provider for NVIDIA NIM API"""
    
    def __init__(self, daily_limit: int = 1000):
        super().__init__("nvidia")
        self.daily_limit = daily_limit
        self.models = {
            "llama-3.1-70b": {"context_length": 8192, "best_for": ["analysis"]},
            "mistral-large": {"context_length": 32768, "best_for": ["research"]}
        }
    
    async def execute(self, prompt: str, model: str = "llama-3.1-70b", **kwargs) -> str:
        """Execute a prompt using NVIDIA NIM API"""
        try:
            # This would use the actual NVIDIA API
            # For now, we'll just return a mock response
            logger.info(f"Executing prompt with NVIDIA {model}")
            return f"NVIDIA {model} response: {prompt[:50]}..."
        except Exception as e:
            logger.error(f"Error executing prompt with NVIDIA: {e}")
            raise
    
    def get_status(self) -> Dict[str, Any]:
        """Get the status of this provider"""
        return {
            "name": self.name,
            "models": list(self.models.keys()),
            "daily_limit": self.daily_limit
        }

class GeminiProvider(ProviderBase):
    """Provider for Google Gemini API"""
    
    def __init__(self, rate_limit: int = 60):
        super().__init__("google")
        self.rate_limit = rate_limit
        self.models = {
            "gemini-1.5-flash": {"context_length": 1000000, "best_for": ["orchestration", "summarization", "multimodal"]}
        }
    
    async def execute(self, prompt: str, model: str = "gemini-1.5-flash", **kwargs) -> str:
        """Execute a prompt using Google Gemini API"""
        try:
            # This would use the actual Google API
            # For now, we'll just return a mock response
            logger.info(f"Executing prompt with Google {model}")
            return f"Google {model} response: {prompt[:50]}..."
        except Exception as e:
            logger.error(f"Error executing prompt with Google: {e}")
            raise
    
    def get_status(self) -> Dict[str, Any]:
        """Get the status of this provider"""
        return {
            "name": self.name,
            "models": list(self.models.keys()),
            "rate_limit": self.rate_limit
        }

class HFProvider(ProviderBase):
    """Provider for Hugging Face Inference API"""
    
    def __init__(self, rate_limit: int = 10):
        super().__init__("huggingface")
        self.rate_limit = rate_limit
        self.models = {
            "starcoder": {"context_length": 8192, "best_for": ["code"]},
            "all-MiniLM-L6-v2": {"context_length": 256, "best_for": ["embedding"]}
        }
    
    async def execute(self, prompt: str, model: str = "starcoder", **kwargs) -> str:
        """Execute a prompt using Hugging Face Inference API"""
        try:
            # This would use the actual Hugging Face API
            # For now, we'll just return a mock response
            logger.info(f"Executing prompt with Hugging Face {model}")
            return f"Hugging Face {model} response: {prompt[:50]}..."
        except Exception as e:
            logger.error(f"Error executing prompt with Hugging Face: {e}")
            raise
    
    def get_status(self) -> Dict[str, Any]:
        """Get the status of this provider"""
        return {
            "name": self.name,
            "models": list(self.models.keys()),
            "rate_limit": self.rate_limit
        }

class TogetherProvider(ProviderBase):
    """Provider for Together AI API"""
    
    def __init__(self, credits: float = 25.0):
        super().__init__("together")
        self.credits = credits
        self.models = {
            "codellama": {"context_length": 16384, "best_for": ["code"]},
            "deepseek-67b": {"context_length": 32768, "best_for": ["analysis"]}
        }
    
    async def execute(self, prompt: str, model: str = "codellama", **kwargs) -> str:
        """Execute a prompt using Together AI API"""
        try:
            # This would use the actual Together AI API
            # For now, we'll just return a mock response
            logger.info(f"Executing prompt with Together {model}")
            return f"Together {model} response: {prompt[:50]}..."
        except Exception as e:
            logger.error(f"Error executing prompt with Together: {e}")
            raise
    
    def get_status(self) -> Dict[str, Any]:
        """Get the status of this provider"""
        return {
            "name": self.name,
            "models": list(self.models.keys()),
            "credits": self.credits
        }

class CohereProvider(ProviderBase):
    """Provider for Cohere API"""
    
    def __init__(self, daily_limit: int = 1000):
        super().__init__("cohere")
        self.daily_limit = daily_limit
        self.models = {
            "command": {"context_length": 4096, "best_for": ["general"]},
            "embed": {"context_length": 512, "best_for": ["embedding"]}
        }
    
    async def execute(self, prompt: str, model: str = "embed", **kwargs) -> str:
        """Execute a prompt using Cohere API"""
        try:
            # This would use the actual Cohere API
            # For now, we'll just return a mock response
            logger.info(f"Executing prompt with Cohere {model}")
            return f"Cohere {model} response: {prompt[:50]}..."
        except Exception as e:
            logger.error(f"Error executing prompt with Cohere: {e}")
            raise
    
    def get_status(self) -> Dict[str, Any]:
        """Get the status of this provider"""
        return {
            "name": self.name,
            "models": list(self.models.keys()),
            "daily_limit": self.daily_limit
        }

class SmartAgentRouter:
    """Intelligently routes requests to available free APIs"""
    
    def __init__(self):
        self.providers = {
            'groq': GroqProvider(rate_limit=30),
            'nvidia': NvidiaProvider(daily_limit=1000),
            'google': GeminiProvider(rate_limit=60),
            'huggingface': HFProvider(rate_limit=10),
            'together': TogetherProvider(credits=25),
            'cohere': CohereProvider(daily_limit=1000)
        }
        self.usage_tracker = UsageTracker()
        
        # Task type to provider mapping
        self.task_mapping = {
            'orchestration': ['groq', 'google'],
            'search': ['perplexity', 'tavily', 'serpapi'],
            'analysis': ['nvidia', 'together'],
            'summarization': ['groq', 'google'],
            'code': ['together', 'huggingface'],
            'embedding': ['cohere', 'huggingface']
        }
    
    def get_available_providers(self) -> Dict[str, ProviderBase]:
        """Get all available providers based on usage limits"""
        available = {}
        
        for name, provider in self.providers.items():
            if name == 'groq' and self.usage_tracker.is_available(name, 30):
                available[name] = provider
            elif name == 'nvidia' and self.usage_tracker.is_available(name, 1000):
                available[name] = provider
            elif name == 'google' and self.usage_tracker.is_available(name, 60):
                available[name] = provider
            elif name == 'huggingface' and self.usage_tracker.is_available(name, 10):
                available[name] = provider
            elif name == 'together':
                # Together uses credits instead of request limits
                available[name] = provider
            elif name == 'cohere' and self.usage_tracker.is_available(name, 1000):
                available[name] = provider
        
        return available
    
    def select_best_provider(self, task_type: str, available: Dict[str, ProviderBase]) -> Tuple[str, ProviderBase]:
        """Select the best provider for a given task type"""
        if task_type not in self.task_mapping:
            # Default to a general-purpose provider
            candidates = ['groq', 'google']
        else:
            candidates = self.task_mapping[task_type]
        
        # Try primary providers first
        for provider_name in candidates:
            if provider_name in available:
                return provider_name, available[provider_name]
        
        # If no primary provider is available, use any available provider
        if available:
            provider_name = random.choice(list(available.keys()))
            return provider_name, available[provider_name]
        
        # If no provider is available, raise an exception
        raise Exception("No providers available")
    
    async def route_request(self, task_type: str, prompt: str, complexity: str = "medium", **kwargs) -> Dict[str, Any]:
        """Route a request to the best available provider"""
        try:
            available = self.get_available_providers()
            provider_name, provider = self.select_best_provider(task_type, available)
            
            # Select the appropriate model based on task type and complexity
            model = self._select_model(provider, task_type, complexity)
            
            # Execute the request
            result = await provider.execute(prompt, model=model, **kwargs)
            
            # Record usage
            self.usage_tracker.record_usage(provider_name)
            
            return {
                "result": result,
                "provider": provider_name,
                "model": model
            }
        except Exception as e:
            logger.error(f"Error routing request: {e}")
            raise
    
    def _select_model(self, provider: ProviderBase, task_type: str, complexity: str) -> str:
        """Select the appropriate model based on task type and complexity"""
        if provider.name == "groq":
            if task_type == "orchestration":
                return "mixtral-8x7b"
            elif task_type == "analysis" and complexity == "high":
                return "llama-3.1-70b"
            else:
                return "llama-3.1-8b"
        elif provider.name == "nvidia":
            if complexity == "high":
                return "llama-3.1-70b"
            else:
                return "mistral-large"
        elif provider.name == "google":
            return "gemini-1.5-flash"
        elif provider.name == "huggingface":
            if task_type == "code":
                return "starcoder"
            elif task_type == "embedding":
                return "all-MiniLM-L6-v2"
            else:
                return "starcoder"
        elif provider.name == "together":
            if task_type == "code":
                return "codellama"
            else:
                return "deepseek-67b"
        elif provider.name == "cohere":
            if task_type == "embedding":
                return "embed"
            else:
                return "command"
        
        # Default model if no specific one is found
        return list(provider.models.keys())[0] if hasattr(provider, 'models') and provider.models else "default"
    
    def get_provider_status(self) -> Dict[str, Dict[str, Any]]:
        """Get the status of all providers"""
        status = {}
        
        for name, provider in self.providers.items():
            provider_status = provider.get_status()
            usage = self.usage_tracker.get_usage(name)
            
            if name == "groq":
                limit = 30
                status[name] = {
                    "status": "available" if usage < limit else "rate_limited",
                    "requests_today": usage,
                    "limit": limit,
                    "remaining": limit - usage
                }
            elif name == "nvidia":
                limit = 1000
                status[name] = {
                    "status": "available" if usage < limit else "rate_limited",
                    "requests_today": usage,
                    "limit": limit,
                    "remaining": limit - usage
                }
            elif name == "google":
                limit = 60
                status[name] = {
                    "status": "available" if usage < limit else "rate_limited",
                    "requests_today": usage,
                    "limit": limit,
                    "remaining": limit - usage
                }
            elif name == "huggingface":
                limit = 10
                status[name] = {
                    "status": "available" if usage < limit else "rate_limited",
                    "requests_today": usage,
                    "limit": limit,
                    "remaining": limit - usage
                }
            elif name == "together":
                credits = provider.credits
                status[name] = {
                    "status": "available" if credits > 0 else "no_credits",
                    "credits_used": 25 - credits,  # Assuming starting with 25
                    "credits_total": 25,
                    "remaining": credits
                }
            elif name == "cohere":
                limit = 1000
                status[name] = {
                    "status": "available" if usage < limit else "rate_limited",
                    "requests_today": usage,
                    "limit": limit,
                    "remaining": limit - usage
                }
        
        return status