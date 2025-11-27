"""
Ollama Client Integration for AOD-IA System
Handles communication with local Ollama LLM instances
Supports LLaMA3, Qwen2.5, and other models
"""

import json
from typing import Optional, Dict, Any, List
from loguru import logger
import httpx
import ollama


class OllamaClient:
    """
    Client for interacting with Ollama LLM models
    Provides structured and unstructured query capabilities
    """

    def __init__(
        self,
        model: str = "llama3",
        host: str = "http://localhost:11434",
        timeout: int = 300
    ):
        """
        Initialize Ollama client

        Args:
            model: Default model to use (llama3, qwen2.5, etc.)
            host: Ollama server host
            timeout: Request timeout in seconds
        """
        self.model = model
        self.host = host
        self.timeout = timeout
        self.client = ollama.Client(host=host)
        logger.info(f"OllamaClient initialized with model: {model}")

    def query(
        self,
        prompt: str,
        model: Optional[str] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Execute a simple text query

        Args:
            prompt: User prompt/question
            model: Override default model
            system_prompt: System instructions
            temperature: Sampling temperature (0.0-1.0)
            max_tokens: Maximum response tokens

        Returns:
            Model response as string
        """
        model_to_use = model or self.model

        try:
            messages = []
            if system_prompt:
                messages.append({
                    "role": "system",
                    "content": system_prompt
                })

            messages.append({
                "role": "user",
                "content": prompt
            })

            options = {
                "temperature": temperature,
            }
            if max_tokens:
                options["num_predict"] = max_tokens

            response = self.client.chat(
                model=model_to_use,
                messages=messages,
                options=options
            )

            result = response['message']['content']
            logger.debug(f"Query completed: {len(result)} chars returned")
            return result

        except Exception as e:
            logger.error(f"Ollama query failed: {e}")
            raise

    def query_json(
        self,
        prompt: str,
        model: Optional[str] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 0.3,
        schema: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute a query expecting JSON response

        Args:
            prompt: User prompt
            model: Override default model
            system_prompt: System instructions
            temperature: Lower temp for more consistent JSON
            schema: Expected JSON schema (for validation)

        Returns:
            Parsed JSON response as dictionary
        """
        json_instruction = "\n\nRESPOND ONLY WITH VALID JSON. No explanatory text before or after."

        full_system = system_prompt or ""
        full_system += json_instruction

        response = self.query(
            prompt=prompt,
            model=model,
            system_prompt=full_system,
            temperature=temperature
        )

        # Extract JSON from response (handle markdown code blocks)
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        if response.startswith("```"):
            response = response[3:]
        if response.endswith("```"):
            response = response[:-3]

        response = response.strip()

        try:
            result = json.loads(response)
            logger.debug(f"JSON parsed successfully: {len(result)} keys")
            return result
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            logger.error(f"Response was: {response[:500]}")
            # Return a fallback structure
            return {"error": "JSON parse failed", "raw_response": response}

    def analyze_long_text(
        self,
        text: str,
        analysis_prompt: str,
        model: Optional[str] = None,
        chunk_size: int = 4000,
        overlap: int = 200
    ) -> List[str]:
        """
        Analyze long documents by chunking
        Useful for 20-50 page doctrinal documents

        Args:
            text: Long text to analyze
            analysis_prompt: Analysis instructions
            model: Override default model
            chunk_size: Characters per chunk
            overlap: Overlap between chunks

        Returns:
            List of analysis results per chunk
        """
        model_to_use = model or self.model

        # Split into chunks
        chunks = []
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunks.append(text[start:end])
            start = end - overlap

        logger.info(f"Analyzing {len(text)} chars in {len(chunks)} chunks")

        results = []
        for i, chunk in enumerate(chunks):
            logger.debug(f"Processing chunk {i+1}/{len(chunks)}")

            chunk_prompt = f"{analysis_prompt}\n\n--- Document Chunk {i+1}/{len(chunks)} ---\n{chunk}"

            result = self.query(
                prompt=chunk_prompt,
                model=model_to_use,
                temperature=0.5
            )
            results.append(result)

        return results

    def generate_with_context(
        self,
        prompt: str,
        context: Dict[str, Any],
        model: Optional[str] = None,
        temperature: float = 0.7
    ) -> str:
        """
        Generate response with structured context

        Args:
            prompt: Main prompt
            context: Contextual information (OFD, PMESII, etc.)
            model: Override default model
            temperature: Sampling temperature

        Returns:
            Generated response
        """
        context_str = "### OPERATIONAL CONTEXT ###\n"
        for key, value in context.items():
            context_str += f"{key.upper()}: {value}\n"

        full_prompt = f"{context_str}\n\n### TASK ###\n{prompt}"

        return self.query(
            prompt=full_prompt,
            model=model,
            temperature=temperature
        )

    def list_models(self) -> List[str]:
        """
        List available Ollama models

        Returns:
            List of model names
        """
        try:
            models = self.client.list()
            model_names = [m['name'] for m in models['models']]
            logger.info(f"Available models: {model_names}")
            return model_names
        except Exception as e:
            logger.error(f"Failed to list models: {e}")
            return []

    def pull_model(self, model: str) -> bool:
        """
        Pull/download a model if not available

        Args:
            model: Model name to pull

        Returns:
            True if successful
        """
        try:
            logger.info(f"Pulling model: {model}")
            self.client.pull(model)
            logger.info(f"Model {model} pulled successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to pull model {model}: {e}")
            return False

    def validate_connection(self) -> bool:
        """
        Validate connection to Ollama server

        Returns:
            True if connected and working
        """
        try:
            # Simple test query
            response = self.query("Respond with OK", temperature=0.1)
            logger.info("Ollama connection validated")
            return True
        except Exception as e:
            logger.error(f"Ollama connection failed: {e}")
            return False


# Singleton instance
_client_instance: Optional[OllamaClient] = None


def get_ollama_client(model: str = "llama3") -> OllamaClient:
    """
    Get or create singleton Ollama client instance

    Args:
        model: Default model to use

    Returns:
        OllamaClient instance
    """
    global _client_instance
    if _client_instance is None:
        _client_instance = OllamaClient(model=model)
    return _client_instance
