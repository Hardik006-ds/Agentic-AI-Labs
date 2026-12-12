"""
Settings and LLM connection.
The LLM is Groq's free tier (it speaks the same language as OpenAI, so AutoGen can use it).
The API key is read from an environment variable or Colab Secrets. It is never written in the code.
"""
import os

from autogen_core.models import ModelInfo
from autogen_ext.models.openai import OpenAIChatCompletionClient
from openai import OpenAI

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
PREFERRED_MODELS = ["llama-3.3-70b-versatile", "openai/gpt-oss-120b", "openai/gpt-oss-20b",
                    "llama-3.1-8b-instant", "qwen/qwen3-32b"]
MAX_MESSAGES = 12          # hard limit on the group chat, so it can never run forever


def get_api_key() -> str:
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        try:                                            # Google Colab Secrets
            from google.colab import userdata
            key = userdata.get("GROQ_API_KEY")
        except Exception:
            key = None
    if not key:
        raise RuntimeError("GROQ_API_KEY not found. Set it as an environment variable "
                           "(or in Colab Secrets). Get a free key at console.groq.com/keys")
    return key


def pick_model(api_key: str) -> str:
    """Ask Groq which models are available and use the first one from our preferred list."""
    available = [m.id for m in OpenAI(api_key=api_key, base_url=GROQ_BASE_URL).models.list().data]
    for name in PREFERRED_MODELS:
        if name in available:
            return name
    raise RuntimeError(f"None of the preferred models are available. Groq offers: {available}")


def create_model_client() -> OpenAIChatCompletionClient:
    api_key = get_api_key()
    model = pick_model(api_key)
    return OpenAIChatCompletionClient(
        model=model,
        api_key=api_key,
        base_url=GROQ_BASE_URL,
        # AutoGen does not know Groq's models, so we describe what the model can do
        model_info=ModelInfo(vision=False, function_calling=True, json_output=False,
                             family="unknown", structured_output=False),
        add_name_prefixes=True,            # each message is shown to the LLM as "AgentName: text"
        include_name_in_message=False,     # Groq does not need the extra 'name' field
        temperature=0.4,
        max_retries=3,
    )
