#!/usr/bin/env python3
"""
LLM Backend Configuration
=========================

Unified interface for multiple LLM providers:
- OpenAI (GPT-4, GPT-4o, GPT-4o-mini)
- Google Gemini (gemini-pro, gemini-1.5-pro, gemini-2.0-flash)
- vLLM (Llama 3, Llama 4, Mistral, etc.)
- Ollama (local models)

Usage:
    from llm_backends import get_llm_client, LLMConfig
    
    # Auto-detect based on environment
    client = get_llm_client()
    
    # Or specify explicitly
    client = get_llm_client(provider="gemini", model="gemini-1.5-pro")
    client = get_llm_client(provider="vllm", model="meta-llama/Llama-3.3-70B-Instruct")
    
    # Use unified interface
    response = client.generate("Your prompt here")

Environment Variables:
    OPENAI_API_KEY      - For OpenAI models
    GOOGLE_API_KEY      - For Google Gemini models
    VLLM_API_BASE       - vLLM server URL (default: http://localhost:8000/v1)
    OLLAMA_API_BASE     - Ollama server URL (default: http://localhost:11434)
    LLM_PROVIDER        - Default provider (openai, gemini, vllm, ollama)
    LLM_MODEL           - Default model name
"""

import os
import json
import logging
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Union
from enum import Enum

from dotenv import load_dotenv
load_dotenv()

logger = logging.getLogger(__name__)


# =============================================================================
# Configuration
# =============================================================================

class LLMProvider(Enum):
    OPENAI = "openai"
    GEMINI = "gemini"
    VLLM = "vllm"
    OLLAMA = "ollama"


@dataclass
class LLMConfig:
    """Configuration for LLM backend."""
    provider: LLMProvider
    model: str
    api_key: Optional[str] = None
    api_base: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 4000
    timeout: int = 120
    
    # Provider-specific settings
    extra_params: Dict[str, Any] = field(default_factory=dict)


# Default model recommendations per provider
DEFAULT_MODELS = {
    LLMProvider.OPENAI: "gpt-4o-mini",
    LLMProvider.GEMINI: "gemini-1.5-flash",
    LLMProvider.VLLM: "meta-llama/Llama-3.1-8B-Instruct",
    LLMProvider.OLLAMA: "llama3.1:8b",
}

# Model capabilities (for selecting appropriate model)
MODEL_CAPABILITIES = {
    # OpenAI
    "gpt-4o": {"context": 128000, "quality": "high", "speed": "medium"},
    "gpt-4o-mini": {"context": 128000, "quality": "medium", "speed": "fast"},
    "gpt-4-turbo": {"context": 128000, "quality": "high", "speed": "slow"},
    
    # Gemini
    "gemini-1.5-pro": {"context": 1000000, "quality": "high", "speed": "medium"},
    "gemini-1.5-flash": {"context": 1000000, "quality": "medium", "speed": "fast"},
    "gemini-2.0-flash": {"context": 1000000, "quality": "medium", "speed": "fast"},
    
    # Llama (via vLLM or Ollama)
    "meta-llama/Llama-3.3-70B-Instruct": {"context": 128000, "quality": "high", "speed": "slow"},
    "meta-llama/Llama-3.1-70B-Instruct": {"context": 128000, "quality": "high", "speed": "slow"},
    "meta-llama/Llama-3.1-8B-Instruct": {"context": 128000, "quality": "medium", "speed": "fast"},
    "llama3.1:70b": {"context": 128000, "quality": "high", "speed": "slow"},
    "llama3.1:8b": {"context": 128000, "quality": "medium", "speed": "fast"},
}


# =============================================================================
# Abstract Base Client
# =============================================================================

class BaseLLMClient(ABC):
    """Abstract base class for LLM clients."""
    
    def __init__(self, config: LLMConfig):
        self.config = config
        self.call_count = 0
        self.total_tokens = 0
    
    @abstractmethod
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """Generate a response from the LLM."""
        pass
    
    @abstractmethod
    def generate_with_messages(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """Generate a response from a list of messages."""
        pass
    
    def get_stats(self) -> Dict:
        """Get usage statistics."""
        return {
            "provider": self.config.provider.value,
            "model": self.config.model,
            "call_count": self.call_count,
            "total_tokens": self.total_tokens
        }


# =============================================================================
# OpenAI Client
# =============================================================================

class OpenAIClient(BaseLLMClient):
    """Client for OpenAI API."""
    
    def __init__(self, config: LLMConfig):
        super().__init__(config)
        
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError("openai package required: pip install openai")
        
        api_key = config.api_key or os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OpenAI API key required. Set OPENAI_API_KEY environment variable.")
        
        self.client = OpenAI(
            api_key=api_key,
            base_url=config.api_base,
            timeout=config.timeout
        )
        
        logger.info(f"Initialized OpenAI client with model: {config.model}")
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        return self.generate_with_messages(messages, temperature, max_tokens, **kwargs)
    
    def generate_with_messages(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        start_time = time.time()
        
        response = self.client.chat.completions.create(
            model=self.config.model,
            messages=messages,
            temperature=temperature or self.config.temperature,
            max_tokens=max_tokens or self.config.max_tokens,
            **kwargs
        )
        
        elapsed = time.time() - start_time
        self.call_count += 1
        self.total_tokens += response.usage.total_tokens
        
        logger.info(f"OpenAI call completed in {elapsed:.1f}s ({response.usage.total_tokens} tokens)")
        
        return response.choices[0].message.content


# =============================================================================
# Google Gemini Client
# =============================================================================

class GeminiClient(BaseLLMClient):
    """Client for Google Gemini API."""
    
    def __init__(self, config: LLMConfig):
        super().__init__(config)
        
        try:
            import google.generativeai as genai
        except ImportError:
            raise ImportError("google-generativeai package required: pip install google-generativeai")
        
        api_key = config.api_key or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("Google API key required. Set GOOGLE_API_KEY environment variable.")
        
        genai.configure(api_key=api_key)
        
        # Configure generation settings
        self.generation_config = genai.GenerationConfig(
            temperature=config.temperature,
            max_output_tokens=config.max_tokens,
        )
        
        self.model = genai.GenerativeModel(
            model_name=config.model,
            generation_config=self.generation_config
        )
        
        logger.info(f"Initialized Gemini client with model: {config.model}")
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        # Gemini handles system prompts differently
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"
        
        start_time = time.time()
        
        # Update generation config if needed
        gen_config = None
        if temperature is not None or max_tokens is not None:
            import google.generativeai as genai
            gen_config = genai.GenerationConfig(
                temperature=temperature or self.config.temperature,
                max_output_tokens=max_tokens or self.config.max_tokens,
            )
        
        response = self.model.generate_content(
            full_prompt,
            generation_config=gen_config
        )
        
        elapsed = time.time() - start_time
        self.call_count += 1
        
        # Estimate tokens (Gemini doesn't always report usage)
        estimated_tokens = len(full_prompt.split()) + len(response.text.split())
        self.total_tokens += estimated_tokens
        
        logger.info(f"Gemini call completed in {elapsed:.1f}s (~{estimated_tokens} tokens)")
        
        return response.text
    
    def generate_with_messages(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        # Convert messages to Gemini format
        import google.generativeai as genai
        
        # Extract system prompt if present
        system_prompt = None
        chat_messages = []
        
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            
            if role == "system":
                system_prompt = content
            elif role == "user":
                chat_messages.append({"role": "user", "parts": [content]})
            elif role == "assistant":
                chat_messages.append({"role": "model", "parts": [content]})
        
        start_time = time.time()
        
        # Create chat session
        chat = self.model.start_chat(history=chat_messages[:-1] if len(chat_messages) > 1 else [])
        
        # Prepare the last message with system prompt if needed
        last_message = chat_messages[-1]["parts"][0] if chat_messages else ""
        if system_prompt:
            last_message = f"{system_prompt}\n\n{last_message}"
        
        gen_config = None
        if temperature is not None or max_tokens is not None:
            gen_config = genai.GenerationConfig(
                temperature=temperature or self.config.temperature,
                max_output_tokens=max_tokens or self.config.max_tokens,
            )
        
        response = chat.send_message(last_message, generation_config=gen_config)
        
        elapsed = time.time() - start_time
        self.call_count += 1
        
        logger.info(f"Gemini chat call completed in {elapsed:.1f}s")
        
        return response.text


# =============================================================================
# vLLM Client (OpenAI-compatible API)
# =============================================================================

class VLLMClient(BaseLLMClient):
    """
    Client for vLLM server (OpenAI-compatible API).
    
    vLLM provides high-throughput inference for open models like Llama.
    
    Start vLLM server:
        python -m vllm.entrypoints.openai.api_server \
            --model meta-llama/Llama-3.1-8B-Instruct \
            --port 8000
    """
    
    def __init__(self, config: LLMConfig):
        super().__init__(config)
        
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError("openai package required: pip install openai")
        
        api_base = config.api_base or os.getenv("VLLM_API_BASE", "http://localhost:8000/v1")
        
        # vLLM uses OpenAI-compatible API
        self.client = OpenAI(
            api_key="EMPTY",  # vLLM doesn't require API key
            base_url=api_base,
            timeout=config.timeout
        )
        
        self.api_base = api_base
        logger.info(f"Initialized vLLM client: {api_base} with model: {config.model}")
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        return self.generate_with_messages(messages, temperature, max_tokens, **kwargs)
    
    def generate_with_messages(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        start_time = time.time()
        
        try:
            response = self.client.chat.completions.create(
                model=self.config.model,
                messages=messages,
                temperature=temperature or self.config.temperature,
                max_tokens=max_tokens or self.config.max_tokens,
                **kwargs
            )
            
            elapsed = time.time() - start_time
            self.call_count += 1
            
            if hasattr(response, 'usage') and response.usage:
                self.total_tokens += response.usage.total_tokens
                logger.info(f"vLLM call completed in {elapsed:.1f}s ({response.usage.total_tokens} tokens)")
            else:
                logger.info(f"vLLM call completed in {elapsed:.1f}s")
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"vLLM call failed: {e}")
            logger.error(f"Ensure vLLM server is running at {self.api_base}")
            raise


# =============================================================================
# Ollama Client
# =============================================================================

class OllamaClient(BaseLLMClient):
    """
    Client for Ollama (local model server).
    
    Ollama makes it easy to run models locally:
        ollama pull llama3.1:8b
        ollama serve
    """
    
    def __init__(self, config: LLMConfig):
        super().__init__(config)
        
        self.api_base = config.api_base or os.getenv("OLLAMA_API_BASE", "http://localhost:11434")
        
        # Check if ollama package is available, otherwise use requests
        try:
            import ollama
            self.use_ollama_package = True
            self.client = ollama.Client(host=self.api_base)
        except ImportError:
            self.use_ollama_package = False
            try:
                import requests
                self.requests = requests
            except ImportError:
                raise ImportError("Either 'ollama' or 'requests' package required")
        
        logger.info(f"Initialized Ollama client: {self.api_base} with model: {config.model}")
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        return self.generate_with_messages(messages, temperature, max_tokens, **kwargs)
    
    def generate_with_messages(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        start_time = time.time()
        
        options = {
            "temperature": temperature or self.config.temperature,
        }
        if max_tokens:
            options["num_predict"] = max_tokens
        
        if self.use_ollama_package:
            response = self.client.chat(
                model=self.config.model,
                messages=messages,
                options=options
            )
            content = response['message']['content']
            
        else:
            # Use requests directly
            response = self.requests.post(
                f"{self.api_base}/api/chat",
                json={
                    "model": self.config.model,
                    "messages": messages,
                    "options": options,
                    "stream": False
                },
                timeout=self.config.timeout
            )
            response.raise_for_status()
            content = response.json()['message']['content']
        
        elapsed = time.time() - start_time
        self.call_count += 1
        
        logger.info(f"Ollama call completed in {elapsed:.1f}s")
        
        return content


# =============================================================================
# Factory Function
# =============================================================================

def get_llm_client(
    provider: Optional[str] = None,
    model: Optional[str] = None,
    **kwargs
) -> BaseLLMClient:
    """
    Get an LLM client based on configuration.
    
    Args:
        provider: LLM provider ('openai', 'gemini', 'vllm', 'ollama')
                  If not specified, auto-detects from environment
        model: Model name. If not specified, uses default for provider
        **kwargs: Additional configuration options
    
    Returns:
        Configured LLM client
    
    Examples:
        # Auto-detect
        client = get_llm_client()
        
        # Explicit provider
        client = get_llm_client(provider="gemini", model="gemini-1.5-pro")
        
        # vLLM with Llama
        client = get_llm_client(
            provider="vllm", 
            model="meta-llama/Llama-3.1-8B-Instruct",
            api_base="http://localhost:8000/v1"
        )
    """
    
    # Determine provider
    if provider is None:
        provider = os.getenv("LLM_PROVIDER", "").lower()
        
        if not provider:
            # Auto-detect based on available API keys
            if os.getenv("OPENAI_API_KEY"):
                provider = "openai"
            elif os.getenv("GOOGLE_API_KEY"):
                provider = "gemini"
            elif os.getenv("VLLM_API_BASE"):
                provider = "vllm"
            elif os.getenv("OLLAMA_API_BASE"):
                provider = "ollama"
            else:
                # Default to checking for local Ollama
                provider = "ollama"
                logger.info("No API keys found. Defaulting to Ollama (local).")
    
    # Parse provider enum
    try:
        provider_enum = LLMProvider(provider.lower())
    except ValueError:
        raise ValueError(f"Unknown provider: {provider}. Choose from: {[p.value for p in LLMProvider]}")
    
    # Determine model
    if model is None:
        model = os.getenv("LLM_MODEL") or DEFAULT_MODELS.get(provider_enum)
    
    # Create config
    config = LLMConfig(
        provider=provider_enum,
        model=model,
        api_key=kwargs.get("api_key"),
        api_base=kwargs.get("api_base"),
        temperature=kwargs.get("temperature", 0.7),
        max_tokens=kwargs.get("max_tokens", 4000),
        timeout=kwargs.get("timeout", 120),
    )
    
    # Create client
    client_classes = {
        LLMProvider.OPENAI: OpenAIClient,
        LLMProvider.GEMINI: GeminiClient,
        LLMProvider.VLLM: VLLMClient,
        LLMProvider.OLLAMA: OllamaClient,
    }
    
    client_class = client_classes[provider_enum]
    return client_class(config)


def list_available_providers() -> Dict[str, bool]:
    """Check which providers are available based on environment."""
    return {
        "openai": bool(os.getenv("OPENAI_API_KEY")),
        "gemini": bool(os.getenv("GOOGLE_API_KEY")),
        "vllm": bool(os.getenv("VLLM_API_BASE")),
        "ollama": True,  # Always available if server is running
    }


# =============================================================================
# Convenience Functions
# =============================================================================

def quick_generate(
    prompt: str,
    system_prompt: Optional[str] = None,
    provider: Optional[str] = None,
    model: Optional[str] = None,
    **kwargs
) -> str:
    """
    Quick one-off generation without managing client lifecycle.
    
    Example:
        response = quick_generate(
            "Design a stabilizing mutation for ubiquitin",
            system_prompt="You are a protein engineer.",
            provider="gemini"
        )
    """
    client = get_llm_client(provider=provider, model=model, **kwargs)
    return client.generate(prompt, system_prompt=system_prompt)


# =============================================================================
# CLI for Testing
# =============================================================================

def main():
    """Test LLM backends."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Test LLM backends")
    parser.add_argument("--provider", "-p", choices=["openai", "gemini", "vllm", "ollama"],
                        help="LLM provider to test")
    parser.add_argument("--model", "-m", help="Model name")
    parser.add_argument("--prompt", default="What is protein thermostability?",
                        help="Test prompt")
    parser.add_argument("--list", "-l", action="store_true",
                        help="List available providers")
    
    args = parser.parse_args()
    
    if args.list:
        print("\nAvailable LLM Providers:")
        print("=" * 40)
        available = list_available_providers()
        for provider, is_available in available.items():
            status = "✓ Available" if is_available else "○ Not configured"
            print(f"  {provider}: {status}")
        print("\nTo configure:")
        print("  OpenAI: export OPENAI_API_KEY='sk-...'")
        print("  Gemini: export GOOGLE_API_KEY='...'")
        print("  vLLM:   export VLLM_API_BASE='http://localhost:8000/v1'")
        print("  Ollama: Run 'ollama serve' (default localhost:11434)")
        return
    
    print("\n" + "=" * 60)
    print("LLM Backend Test")
    print("=" * 60)
    
    try:
        client = get_llm_client(provider=args.provider, model=args.model)
        
        print(f"\nProvider: {client.config.provider.value}")
        print(f"Model: {client.config.model}")
        print(f"\nPrompt: {args.prompt[:50]}...")
        
        print("\nGenerating response...")
        start = time.time()
        response = client.generate(args.prompt)
        elapsed = time.time() - start
        
        print(f"\nResponse ({elapsed:.1f}s):")
        print("-" * 40)
        print(response[:500])
        if len(response) > 500:
            print(f"... ({len(response)} chars total)")
        
        print("\n" + "-" * 40)
        stats = client.get_stats()
        print(f"Stats: {json.dumps(stats, indent=2)}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("  - Check API keys are set correctly")
        print("  - For vLLM/Ollama, ensure server is running")
        print("  - Run with --list to see available providers")


if __name__ == "__main__":
    main()
