# Best Models — Cheapest Cost & Highest Efficiency

> **Purpose**: Pick the best model for each AI task in the Shopify Liquid Generator v3.0, optimized for **lowest cost** and **highest efficiency** (quality per dollar).
>
> **Last Updated**: June 12, 2026
> **Data Sources**: OpenRouter API (live pricing), OpenRouter Rankings, Artificial Analysis Leaderboard, DeepSeek pricing page, Google Gemini pricing, Anthropic pricing, community benchmarks.

---

## Quick Summary — Recommended Cheapest Stack

| # | Task | ⭐ Best Cheap Model | OpenRouter ID | Input $/1M | Output $/1M | Why This One |
| :---: | :--- | :--- | :--- | :---: | :---: | :--- |
| 1 | **Image Description** | Gemini 3.1 Flash Lite | `google/gemini-3.1-flash-lite` | $0.25 | $1.50 | Multimodal vision at ultra-low cost. 1M context. |
| 2 | **Tag Generation** | OpenAI text-embedding-3-small | `openai/text-embedding-3-small` | $0.02 | — | Cheapest reliable embedding. Already in your fallback. |
| 3 | **Embeddings (RAG)** | OpenAI text-embedding-3-small | `openai/text-embedding-3-small` | $0.02 | — | Same model. $0.02/1M tokens is near-free for RAG. |
| 4 | **Code Generation** | DeepSeek V4 Flash | `deepseek/deepseek-v4-flash` | $0.098 | $0.196 | Near-frontier coding at 50x cheaper than Claude. |
| 5 | **IDE Chat** | Gemma 4 27B (Free) | `google/gemma-4-27b-it:free` | **FREE** | **FREE** | Completely free. Great conversational quality. |
| 6 | **IDE Code Edit** | DeepSeek V4 Pro | `deepseek/deepseek-v4-pro` | $0.435 | $0.87 | Strong code editing at 30x cheaper than Claude Sonnet. |

---

## Detailed Breakdown Per Task

---

### 1. 🖼️ Image Description Generation

**Task**: Analyze UI screenshots → structured visual description (layout, colors, typography, spacing).

| Model | Provider | Input $/1M | Output $/1M | Vision? | Context | Efficiency Rating |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Gemini 3.1 Flash Lite** ⭐ | Google | $0.25 | $1.50 | ✅ | 1M | ⭐⭐⭐⭐⭐ |
| Gemini 3.5 Flash | Google | $1.50 | $9.00 | ✅ | 1M | ⭐⭐⭐⭐ |
| GPT-5 Mini | OpenAI | $0.75 | $4.50 | ✅ | 400K | ⭐⭐⭐⭐ |
| Qwen 3.7 Plus | Qwen | $0.32 | $1.28 | ✅ | 1M | ⭐⭐⭐⭐ |
| Claude Haiku (Latest) | Anthropic | $1.00 | $5.00 | ✅ | 200K | ⭐⭐⭐ |

**Why Gemini 3.1 Flash Lite?**
- At **$0.25/1M input tokens**, it's the cheapest multimodal model from a major provider.
- Supports image, video, audio, and file inputs — perfect for UI screenshot analysis.
- 1M token context window handles even large page-level screenshots with ease.
- Google's vision training data is excellent for web/UI pattern recognition.

**Cost comparison for 1 image description job** (~2K input tokens + ~1K output tokens):
| Model | Est. Cost Per Job |
| :--- | :---: |
| Gemini 3.1 Flash Lite | **$0.002** |
| Gemini 3.5 Flash | $0.012 |
| GPT-4o (current) | $0.025 |
| Claude Opus 4.8 | $0.035 |

---

### 2. 🏷️ Tag Generation (Embedding Similarity)

**Task**: Embed user prompt + image description → cosine similarity against candidate tags.

| Model | Provider | Cost / 1M | Dimensions | Efficiency Rating |
| :--- | :--- | :---: | :---: | :---: |
| **OpenAI text-embedding-3-small** ⭐ | OpenAI | $0.02 | 1536 | ⭐⭐⭐⭐⭐ |
| Qwen3-Embedding-4B | Qwen | $0.02 | 1024 | ⭐⭐⭐⭐⭐ |
| Cohere embed-v4 | Cohere | $0.10 | 1024 | ⭐⭐⭐⭐ |
| OpenAI text-embedding-3-large | OpenAI | $0.13 | 3072 | ⭐⭐⭐⭐ |
| Gemini Embedding 001 | Google | $0.15 | 768 | ⭐⭐⭐ |

**Why text-embedding-3-small?**
- **$0.02 per million tokens** — effectively free at your usage volume.
- Already configured as the resilient fallback in your `llm_factory.py`.
- 1536 dimensions is plenty for cosine similarity on 21 candidate tags.
- Well-tested, reliable, fast API response times.

**Cost comparison for 1 tag generation job** (~500 tokens for content + ~200 tokens × 21 candidates):
| Model | Est. Cost Per Job |
| :--- | :---: |
| text-embedding-3-small | **$0.0001** |
| Qwen3-Embedding-4B | $0.0001 |
| sentence-transformers/all-MiniLM-L6-v2 (current HF) | Free (but unreliable) |

---

### 3. 📐 Vector Embeddings for RAG

**Task**: Embed improvement chunks → store in pgVector → retrieve similar past corrections.

| Model | Provider | Cost / 1M | Dimensions | Quality Score | Efficiency Rating |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **OpenAI text-embedding-3-small** ⭐ | OpenAI | $0.02 | 1536 | High | ⭐⭐⭐⭐⭐ |
| Qwen3-Embedding-4B | Qwen | $0.02 | 1024 | High | ⭐⭐⭐⭐⭐ |
| OpenAI text-embedding-3-large | OpenAI | $0.13 | 3072 | Highest | ⭐⭐⭐⭐ |

**Why same as Tag Generation?**
- Your project already shares the embedding model between tag generation and RAG.
- Switching to `text-embedding-3-small` for both eliminates HuggingFace unreliability.
- At $0.02/1M tokens, even 10,000 chunk embeddings would cost less than **$0.01**.

---

### 4. 💻 Code Generation (Primary)

**Task**: Generate Shopify Liquid + CSS + JS + Schema from context bundle.

| Model | Provider | Input $/1M | Output $/1M | Coding Quality | Context | Efficiency Rating |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **DeepSeek V4 Flash** ⭐ (cheapest) | DeepSeek | $0.098 | $0.196 | Good | 1M | ⭐⭐⭐⭐⭐ |
| **DeepSeek V4 Pro** ⭐ (best value) | DeepSeek | $0.435 | $0.87 | Very High | 1M | ⭐⭐⭐⭐⭐ |
| Qwen 3.7 Max | Qwen | $1.25 | $3.75 | High | 1M | ⭐⭐⭐⭐ |
| Gemini 3.5 Flash | Google | $1.50 | $9.00 | High | 1M | ⭐⭐⭐⭐ |
| Kimi K2.7 Code | MoonshotAI | $0.95 | $4.00 | High | 262K | ⭐⭐⭐⭐ |
| Claude Sonnet 4.6 | Anthropic | $3.00 | $15.00 | Very High | 1M | ⭐⭐⭐ |
| gpt-4o (current) | OpenAI | $2.50 | $10.00 | High | 128K | ⭐⭐⭐ |

**Why DeepSeek V4?**
- **V4 Flash** at $0.098/$0.196 is **~50x cheaper than Claude Sonnet** and **~25x cheaper than GPT-4o**.
- **V4 Pro** at $0.435/$0.87 delivers near-frontier code quality at **~17x cheaper than Claude Sonnet**.
- Both support **1M token context** — more than enough for the full context bundle.
- Strong Liquid/HTML/CSS/JS generation quality based on community benchmarks.
- MoE architecture (49B active / 1.6T total for Pro) provides excellent quality-per-dollar.

**Cost comparison for 1 code generation job** (~8K input tokens + ~4K output tokens):
| Model | Est. Cost Per Job |
| :--- | :---: |
| DeepSeek V4 Flash | **$0.002** |
| DeepSeek V4 Pro | **$0.007** |
| Qwen 3.7 Max | $0.025 |
| Gemini 3.5 Flash | $0.048 |
| gpt-4o (current) | $0.060 |
| Claude Sonnet 4.6 | $0.084 |

---

### 5. 💬 IDE Chat Assistant (Conversational)

**Task**: Quick conversational replies in the IDE chat panel (greetings, questions, confirmations).

| Model | Provider | Input $/1M | Output $/1M | Chat Quality | Efficiency Rating |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Gemma 4 27B (Free)** ⭐ | Google | **FREE** | **FREE** | Good | ⭐⭐⭐⭐⭐ |
| **Nemotron 3 Super (Free)** | NVIDIA | **FREE** | **FREE** | Good | ⭐⭐⭐⭐⭐ |
| DeepSeek V4 Flash | DeepSeek | $0.098 | $0.196 | Good | ⭐⭐⭐⭐⭐ |
| Gemini 3.1 Flash Lite | Google | $0.25 | $1.50 | Good | ⭐⭐⭐⭐ |
| Qwen 3.7 Plus | Qwen | $0.32 | $1.28 | Good | ⭐⭐⭐⭐ |

**Why Gemma 4 27B (Free)?**
- **Completely free** on OpenRouter via the `:free` suffix.
- Google's Gemma 4 is a production-quality model, not a toy.
- Excellent for short conversational replies (1-3 sentences).
- Replaces `HuggingFaceH4/zephyr-7b-beta` which is unreliable and often rate-limited.

**Cost comparison for 100 chat messages** (~500 tokens per message):
| Model | Est. Cost for 100 messages |
| :--- | :---: |
| Gemma 4 27B (Free) | **$0.00** |
| DeepSeek V4 Flash | $0.01 |
| Zephyr 7B (current HF) | Free but unreliable |
| Claude Haiku | $0.30 |

---

### 6. 🛠️ IDE Code Editor (File Patches)

**Task**: Take full workspace + user instruction → return modified files only.

| Model | Provider | Input $/1M | Output $/1M | Code Edit Quality | Context | Efficiency Rating |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **DeepSeek V4 Pro** ⭐ | DeepSeek | $0.435 | $0.87 | Very High | 1M | ⭐⭐⭐⭐⭐ |
| Qwen 3.7 Max | Qwen | $1.25 | $3.75 | High | 1M | ⭐⭐⭐⭐ |
| Gemini 3.5 Flash | Google | $1.50 | $9.00 | High | 1M | ⭐⭐⭐⭐ |
| Grok Build 0.1 | xAI | $1.00 | $2.00 | High | 256K | ⭐⭐⭐⭐ |
| Claude Sonnet 4.6 | Anthropic | $3.00 | $15.00 | Very High | 1M | ⭐⭐⭐ |
| gpt-4o (current) | OpenAI | $2.50 | $10.00 | High | 128K | ⭐⭐⭐ |

**Why DeepSeek V4 Pro?**
- At $0.435/$0.87, it's **~7x cheaper than current gpt-4o** for the same quality tier.
- 1M context window means the entire workspace easily fits in context.
- Strong at targeted file edits — understands "change only what was asked."
- Excellent Liquid/CSS/JS comprehension from its training data.

**Cost comparison for 1 code edit session** (~10K input tokens + ~3K output tokens):
| Model | Est. Cost Per Edit |
| :--- | :---: |
| DeepSeek V4 Pro | **$0.007** |
| Qwen 3.7 Max | $0.024 |
| Grok Build 0.1 | $0.016 |
| Gemini 3.5 Flash | $0.042 |
| gpt-4o (current) | $0.055 |
| Claude Sonnet 4.6 | $0.075 |

---

## Total Cost Comparison — Full Pipeline (1 Job End-to-End)

One complete generation job = Image Description + Tag Generation + RAG Retrieval + Code Generation + 1 IDE Chat + 1 IDE Code Edit.

| Stack | Est. Cost Per Full Job |
| :--- | :---: |
| **💰 Cheapest Stack (recommended)** | **~$0.012** |
| Current Stack (gpt-4o + HuggingFace) | ~$0.15 |
| Premium Stack (Claude Sonnet 4.6 everywhere) | ~$0.25 |
| Frontier Stack (Claude Fable 5 + Opus 4.8) | ~$1.20 |

### 💰 Cheapest Stack Breakdown:
| Step | Model | Cost |
| :--- | :--- | :---: |
| Image Description | Gemini 3.1 Flash Lite | $0.002 |
| Tag Embeddings | text-embedding-3-small | $0.0001 |
| RAG Retrieval | text-embedding-3-small | $0.0001 |
| Code Generation | DeepSeek V4 Flash | $0.002 |
| IDE Chat | Gemma 4 27B (Free) | $0.000 |
| IDE Code Edit | DeepSeek V4 Pro | $0.007 |
| **TOTAL** | | **~$0.012** |

> ⚡ **That's approximately 12x cheaper than the current stack and 100x cheaper than a premium Anthropic stack.**

---

## How to Access These Models via OpenRouter

All models listed above are available through **OpenRouter** (`https://openrouter.ai/api/v1`), which provides an OpenAI-compatible API. This means you can use `ChatOpenAI` from LangChain with a custom `base_url`.

### Example `.env` Configuration (Cheapest Stack):
```env
# Use OpenRouter as the unified gateway
OPENROUTER_API_KEY=sk-or-v1-your-key-here

# Image Description
IMAGE_DESC_PROVIDER=google
IMAGE_DESC_MODEL=gemini-3.1-flash-lite

# Code Generation
CODE_GEN_PROVIDER=deepseek
CODE_GEN_MODEL=deepseek-v4-flash

# Embeddings (Tags + RAG)
EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-small

# IDE Chat (Conversational)
EDITOR_CHAT_PROVIDER=google
EDITOR_CHAT_MODEL=gemma-4-27b-it

# IDE Code Edit
EDITOR_CODE_PROVIDER=deepseek
EDITOR_CODE_MODEL=deepseek-v4-pro
```

---

## Important Notes

1. **Pricing changes frequently** — Always verify current rates at [openrouter.ai/models](https://openrouter.ai/models).
2. **Free tier models have rate limits** — If you hit limits on Gemma 4, fall back to DeepSeek V4 Flash ($0.098/1M).
3. **Quality vs Cost tradeoff** — DeepSeek V4 Flash is cheapest but may need the self-healing loop more often. DeepSeek V4 Pro is the sweet spot.
4. **Prompt Caching** — Anthropic and Google support prompt caching (up to 90% savings on repeated system prompts). Factor this in if you use Claude.
5. **OpenRouter routing** — Use "Balanced" routing for best price-performance. Use "Performance" routing when quality matters most.
