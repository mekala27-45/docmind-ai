# AI Providers

DocMind AI supports multiple AI providers for answer generation. Every provider implements the same `BaseProvider` interface, making them interchangeable.

---

## Provider Overview

| Provider | Class | API Key Required | Cost | Quality |
|----------|-------|------------------|------|---------|
| **Mock Provider** | `MockProvider` | No | Free | Extractive (keyword-based) |
| **Gemini** | `GeminiProvider` | Yes (`GEMINI_API_KEY`) | Free tier (15 RPM) | Generative (LLM) |

---

## Mock Provider (Default)

The Mock Provider is an extractive Q&A engine that works entirely offline with zero API keys. It is the default provider and is always available.

### How It Works

1. Extract keywords from the user's question (stop words removed)
2. Split each retrieved context chunk into sentences
3. Score every sentence by keyword overlap with the question
4. Return the top 4 highest-scoring sentences as the answer
5. Prepend a confidence prefix based on the top score

```python
from docmind_ai.ai.mock_provider import MockProvider

provider = MockProvider()
print(provider.name)           # "Mock Provider (Extractive)"
print(provider.is_available()) # True -- always available

answer = provider.generate_answer(
    question="What is machine learning?",
    context_chunks=["Machine learning is a subset of AI..."],
)
```

### Strengths and Limitations

**Strengths:**

- Zero cost, zero configuration, zero network calls
- Deterministic and reproducible
- Works in air-gapped environments
- Answers are always grounded in source text

**Limitations:**

- Cannot synthesize or rephrase information
- Cannot answer questions that require reasoning across multiple passages
- Answer quality depends on keyword overlap

---

## Gemini Provider

The Gemini Provider uses Google's **Gemini 2.0 Flash** model to generate natural-language answers grounded in the retrieved context.

### Setup

1. Get a free API key from [Google AI Studio](https://aistudio.google.com/apikey)
2. Set the environment variable:

```bash
export GEMINI_API_KEY="your-api-key-here"
```

3. Install the optional dependency:

```bash
pip install "docmind-ai[gemini]"
# or
pip install google-generativeai
```

### Usage

```python
from docmind_ai.ai.gemini_provider import GeminiProvider

provider = GeminiProvider(
    api_key="your-key",      # or set GEMINI_API_KEY env var
    model="gemini-2.0-flash", # default
    temperature=0.2,          # low temperature for factual answers
    max_output_tokens=1024,
)

print(provider.is_available())  # True if API key is set

answer = provider.generate_answer(
    question="Summarize the key findings.",
    context_chunks=["Chunk 1 text...", "Chunk 2 text..."],
    conversation_history="User: What is the report about?\nAssistant: ...",
)
```

### Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `api_key` | `GEMINI_API_KEY` env var | Google AI API key |
| `model` | `gemini-2.0-flash` | Gemini model name |
| `temperature` | `0.2` | Controls randomness (lower = more factual) |
| `max_output_tokens` | `1024` | Maximum response length |

### System Prompt

The Gemini provider uses a carefully crafted system prompt that instructs the model to:

- Answer based ONLY on the provided context
- Cite specific parts of the context
- Be concise but thorough
- Never fabricate information not in the context
- Indicate uncertainty with "Based on the available context..."

### Free Tier Limits

Google Gemini's free tier allows **15 requests per minute**. DocMind AI's default rate limit configuration matches this.

---

## Provider Fallback Chain

The `RAGPipeline` implements automatic fallback. If the configured provider fails (network error, rate limit, missing API key), it falls back to the Mock Provider:

```
User Question
    |
    v
[Configured Provider] --error--> [MockProvider]
    |                                  |
    v                                  v
  Answer                            Answer
```

This means the application never crashes due to a provider failure -- it gracefully degrades to extractive answers.

```python
from docmind_ai.ai.rag_pipeline import RAGPipeline

# Even if Gemini fails, you'll get an extractive answer
pipeline = RAGPipeline(store, provider=gemini_provider)
answer = pipeline.ask("What happened in Q3?")
# answer.model_used will indicate which provider was actually used
```

---

## RAG Pipeline Flow

The complete flow from question to answer:

```mermaid
flowchart TD
    Q["User Question"] --> R["Retrieve top-k chunks"]
    R --> CTX["Build context from chunks"]
    CTX --> GEN["Generate answer via provider"]
    GEN --> CIT["Build citations from chunks"]
    CIT --> CONF["Calculate confidence score"]
    CONF --> MEM["Update conversation memory"]
    MEM --> ANS["Return Answer object"]

    style Q fill:#6366F1,color:#fff
    style ANS fill:#10B981,color:#fff
```

1. **Retrieve** -- `VectorStore.search()` finds the most relevant chunks
2. **Context** -- chunk texts are concatenated into a context string
3. **Generate** -- the AI provider produces an answer from the context
4. **Citations** -- unique (filename, page) pairs are extracted from retrieved chunks
5. **Confidence** -- computed from retrieval scores (60% top + 40% average)
6. **Memory** -- the question and a truncated answer are stored for multi-turn context

---

## Custom Providers

Implement `BaseProvider` to create your own provider:

```python
from docmind_ai.ai.base import BaseProvider

class MyProvider(BaseProvider):
    @property
    def name(self) -> str:
        return "My Custom Provider"

    def is_available(self) -> bool:
        return True

    def generate_answer(
        self,
        question: str,
        context_chunks: list[str],
        conversation_history: str = "",
    ) -> str:
        # Your generation logic
        return "Generated answer..."

    def summarize(self, text: str) -> str:
        return text[:500]

# Use it in the pipeline
pipeline = RAGPipeline(store, provider=MyProvider())
```
