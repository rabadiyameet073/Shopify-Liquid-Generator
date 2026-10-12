# AI Models, APIs & Features — Shopify Liquid Generator v3.0

> **Last Updated**: June 12, 2026
> **Data Sources**: OpenRouter API, OpenRouter Rankings, Artificial Analysis Leaderboard, community benchmarks, provider pricing pages.

---

## Part 1 — All AI Model Types Used in This Project

This project uses **6 distinct AI capabilities**. Each one requires a specific type of model or API.

---

### 1. 🖼️ Image Description Generation (Vision / Multimodal)

| Field | Detail |
| :--- | :--- |
| **Purpose** | Analyze uploaded UI screenshots (component + full section) and produce a structured Markdown visual description (layout type, design pattern, color palette, typography, spacing). |
| **Where Used** | Flow A → Step 2 (New Generation pipeline) |
| **Service File** | `backend/services/image_description.py` |
| **Current Default** | Provider: `huggingface` · Model: `Salesforce/blip2-opt-2.7b` |
| **Fallback Chain** | OpenAI `gpt-4o` → Google `gemini-2.5-flash` |
| **Env Keys** | `IMAGE_DESC_PROVIDER`, `IMAGE_DESC_MODEL` |
| **Requirement** | Must accept image input (multimodal). Must return structured text output. |

---

### 2. 🏷️ Tag Generation (Embedding + Semantic Similarity)

| Field | Detail |
| :--- | :--- |
| **Purpose** | Auto-generate semantic tags (e.g. `hero`, `cta`, `dark-theme`, `split-layout`) by comparing the user's prompt + image description against a candidate tag list using cosine similarity on embeddings. |
| **Where Used** | Flow A → Step 3 (New Generation pipeline) |
| **Service File** | `backend/services/tag_service.py` |
| **Current Default** | Uses the Embedding model (see #3 below) |
| **Env Keys** | `EMBEDDING_PROVIDER`, `EMBEDDING_MODEL` |
| **Requirement** | Needs an embedding model that produces dense vectors for semantic similarity matching. |

---

### 3. 📐 Vector Embeddings (RAG Retrieval + Storage)

| Field | Detail |
| :--- | :--- |
| **Purpose** | (a) Generate query embeddings to search pgVector for top-5 similar past improvements (RAG context for code gen). (b) Embed improvement chunks during "Save-To-Model" learning flow and store in pgVector. |
| **Where Used** | Flow A → Step 4 (Vector Context Retrieval), Flow D → Step 7 (Embedding Generation) |
| **Service File** | `backend/services/vector_service.py` |
| **Current Default** | Provider: `huggingface` · Model: `sentence-transformers/all-MiniLM-L6-v2` |
| **Fallback** | OpenAI `text-embedding-3-small` (automatic resilient fallback) |
| **Env Keys** | `EMBEDDING_PROVIDER`, `EMBEDDING_MODEL` |
| **Requirement** | Must produce fixed-dimension dense vector embeddings. Must be compatible with pgVector storage. |

---

### 4. 💻 Code Generation (Primary — Shopify Liquid + CSS + JS + Schema)

| Field | Detail |
| :--- | :--- |
| **Purpose** | Generate production-ready Shopify Liquid sections, CSS, JavaScript, and JSON schema files from the full context bundle (visual description + user prompt + tags + RAG context). Includes a self-healing validation loop using `shopify theme check`. |
| **Where Used** | Flow A → Step 5 (Code Generation), Flow D → Step 4 (Improvement Summary) |
| **Service File** | `backend/services/code_generation.py` |
| **Current Default** | Provider: `openai` · Model: `gpt-4o` |
| **Alternatives** | Anthropic Claude (`claude-3-5-sonnet`), Google Gemini (`gemini-2.5-pro`) |
| **Env Keys** | `CODE_GEN_PROVIDER`, `CODE_GEN_MODEL` |
| **Requirement** | Must handle large context windows. Must follow strict formatting rules (fenced code blocks with file paths). Must generate syntactically valid Liquid/CSS/JS. |

---

### 5. 💬 IDE Chat Assistant (Conversational Reply)

| Field | Detail |
| :--- | :--- |
| **Purpose** | Handle conversational messages (greetings, questions, confirmations) in the Monaco IDE chat panel. Fast, lightweight, human-like responses. |
| **Where Used** | Flow C → AI Editor Assistant (conversational branch) |
| **Service File** | `backend/services/editor_chat_service.py` |
| **Current Default** | Provider: `huggingface` · Model: `HuggingFaceH4/zephyr-7b-beta` |
| **Fallback** | Falls back to Code Edit model if HF is unavailable |
| **Env Keys** | `EDITOR_CHAT_PROVIDER`, `EDITOR_CHAT_MODEL` |
| **Requirement** | Must be fast and cheap. Conversational quality matters more than coding ability. |

---

### 6. 🛠️ IDE Code Editor (File Patch Generation)

| Field | Detail |
| :--- | :--- |
| **Purpose** | Receive the full workspace state (Liquid, CSS, JS, Schema files) + user instruction, and return only the modified files as complete file patches. Includes self-healing validation loop. |
| **Where Used** | Flow C → AI Editor Assistant (code edit branch) |
| **Service File** | `backend/services/editor_chat_service.py` |
| **Current Default** | Provider: `openai` · Model: defaults to `CODE_GEN_MODEL` (gpt-4o) |
| **Env Keys** | `EDITOR_CODE_PROVIDER`, `EDITOR_CODE_MODEL` |
| **Requirement** | Must understand Shopify Liquid syntax. Must follow master prompt rules. Must output fenced code blocks with exact file paths. |

---

## Part 2 — Best Models from OpenRouter Rankings (June 2026)

> Based on OpenRouter Rankings, Artificial Analysis Intelligence Index, Design Arena benchmarks, and community usage data as of June 12, 2026.

---

### 🖼️ 1. Image Description Generation — Best Vision Models

| Rank | Model | Provider | OpenRouter ID | Input $/1M | Output $/1M | Why It's Best |
| :---: | :--- | :--- | :--- | :---: | :---: | :--- |
| 🥇 | **Claude Fable 5** | Anthropic | `anthropic/claude-fable-5` | $10.00 | $50.00 | #1 Intelligence Index (64.9). Best multimodal reasoning for complex UI layouts. |
| 🥈 | **Gemini 3.5 Flash** | Google | `google/gemini-3.5-flash` | $1.50 | $9.00 | Near-Pro vision quality at Flash pricing. Supports image+video+audio. 1M context. |
| 🥉 | **Claude Opus 4.8** | Anthropic | `anthropic/claude-opus-4.8` | $5.00 | $25.00 | Intelligence Index 61.4. Excellent structured description generation. |
| 4 | **GPT-5 Mini** | OpenAI | `~openai/gpt-mini-latest` | $0.75 | $4.50 | Best budget multimodal from OpenAI. Solid for UI screenshots. |
| 5 | **Gemini 3.1 Flash Lite** | Google | `google/gemini-3.1-flash-lite` | $0.25 | $1.50 | Ultra-cheap vision. Good for high-volume, simpler UI descriptions. |

---

### 🏷️ 2. Tag Generation — Best Embedding Models (for Semantic Similarity)

| Rank | Model | Provider | Cost / 1M Tokens | Why It's Best |
| :---: | :--- | :--- | :---: | :--- |
| 🥇 | **OpenAI text-embedding-3-large** | OpenAI | $0.13 | Industry standard. Matryoshka dimensions. Best general-purpose accuracy. |
| 🥈 | **Cohere embed-v4** | Cohere | $0.10 | Best multilingual retrieval. 100+ languages. |
| 🥉 | **Gemini Embedding 001** | Google | $0.15 | Strong for coding/technical domains. Broad domain support. |
| 4 | **Qwen3-Embedding-4B** | Qwen | $0.02 | Cheapest high-quality embedding. Excellent for budget RAG. |
| 5 | **OpenAI text-embedding-3-small** | OpenAI | $0.02 | Lightweight, fast. Already used as fallback in this project. |

---

### 📐 3. Vector Embeddings (RAG) — Same as Tag Generation above

The embedding model is shared between tag generation (cosine similarity matching) and RAG vector storage/retrieval. See the table above.

**Recommendation**: Use **OpenAI text-embedding-3-small** ($0.02/1M) for cost efficiency, or **text-embedding-3-large** ($0.13/1M) for maximum retrieval accuracy.

---

### 💻 4. Code Generation — Best Coding Models

| Rank | Model | Provider | OpenRouter ID | Input $/1M | Output $/1M | Coding Index | Why It's Best |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| 🥇 | **Claude Fable 5** | Anthropic | `anthropic/claude-fable-5` | $10.00 | $50.00 | 62.0 | #1 on Design Arena for code, UI components, websites, game dev. |
| 🥈 | **Claude Opus 4.8** | Anthropic | `anthropic/claude-opus-4.8` | $5.00 | $25.00 | 56.7 | Agentic Index 77.8. #1 on Android native, mobile apps, full-stack agents. |
| 🥉 | **Claude Sonnet 4.6** | Anthropic | `anthropic/claude-sonnet-4.6` | $3.00 | $15.00 | ~55 | Best performance-to-price ratio. Ideal for daily coding agents. |
| 4 | **Gemini 3.5 Flash** | Google | `google/gemini-3.5-flash` | $1.50 | $9.00 | 45.0 | Flash-tier cost, near-Pro coding. Strong on ASCII art, SVG, UI components. |
| 5 | **DeepSeek V4 Pro** | DeepSeek | `deepseek/deepseek-v4-pro` | $0.435 | $0.87 | ~48 | Near-frontier coding at 10x cheaper than Claude. 1M context. |
| 6 | **Qwen 3.7 Max** | Qwen | `qwen/qwen3.7-max` | $1.25 | $3.75 | 50.1 | Strong on UI component + website Design Arena. Great value. |
| 7 | **DeepSeek V4 Flash** | DeepSeek | `deepseek/deepseek-v4-flash` | $0.098 | $0.196 | ~40 | Ultra-cheap coding. Best for boilerplate, simple functions. |
| 8 | **Kimi K2.7 Code** | MoonshotAI | `moonshotai/kimi-k2.7-code` | $0.95 | $4.00 | — | Purpose-built for end-to-end programming tasks. 262K context. |

---

### 💬 5. IDE Chat Assistant — Best Conversational Models

| Rank | Model | Provider | OpenRouter ID | Input $/1M | Output $/1M | Why It's Best |
| :---: | :--- | :--- | :--- | :---: | :---: | :--- |
| 🥇 | **Gemma 4 27B** | Google | `google/gemma-4-27b-it:free` | **FREE** | **FREE** | Free, fast, great conversational quality. |
| 🥈 | **Gemini 3.1 Flash Lite** | Google | `google/gemini-3.1-flash-lite` | $0.25 | $1.50 | Ultra-fast, ultra-cheap. Perfect for chat panel replies. |
| 🥉 | **Claude Haiku (Latest)** | Anthropic | `~anthropic/claude-haiku-latest` | $1.00 | $5.00 | Fastest Claude. Best quality-per-dollar for conversational AI. |
| 4 | **DeepSeek V4 Flash** | DeepSeek | `deepseek/deepseek-v4-flash` | $0.098 | $0.196 | Near-free conversational quality. |
| 5 | **Qwen 3.7 Plus** | Qwen | `qwen/qwen3.7-plus` | $0.32 | $1.28 | Strong reasoning at low cost. Good for IDE chat. |

---

### 🛠️ 6. IDE Code Editor — Best Code Patch Models

| Rank | Model | Provider | OpenRouter ID | Input $/1M | Output $/1M | Why It's Best |
| :---: | :--- | :--- | :--- | :---: | :---: | :--- |
| 🥇 | **Claude Sonnet 4.6** | Anthropic | `anthropic/claude-sonnet-4.6` | $3.00 | $15.00 | Best for targeted file patches. Understands workspace context deeply. |
| 🥈 | **Claude Opus 4.8** | Anthropic | `anthropic/claude-opus-4.8` | $5.00 | $25.00 | Best for complex multi-file refactoring in IDE. |
| 🥉 | **Gemini 3.5 Flash** | Google | `google/gemini-3.5-flash` | $1.50 | $9.00 | Good balance of speed and code edit quality at Flash pricing. |
| 4 | **DeepSeek V4 Pro** | DeepSeek | `deepseek/deepseek-v4-pro` | $0.435 | $0.87 | Budget-friendly code edits with strong accuracy. |
| 5 | **Grok Build 0.1** | xAI | `x-ai/grok-build-0.1` | $1.00 | $2.00 | Built specifically for agentic coding workflows. Fast. |

---

## Part 3 — Current vs. Recommended Configuration

| Task | Current Model | ⭐ Recommended (Best Quality) | 💰 Recommended (Best Value) |
| :--- | :--- | :--- | :--- |
| **Image Description** | `Salesforce/blip2-opt-2.7b` (HF) | `google/gemini-3.5-flash` | `google/gemini-3.1-flash-lite` |
| **Tag Generation** | `sentence-transformers/all-MiniLM-L6-v2` (HF) | `text-embedding-3-large` (OpenAI) | `text-embedding-3-small` (OpenAI) |
| **Embeddings (RAG)** | `sentence-transformers/all-MiniLM-L6-v2` (HF) | `text-embedding-3-large` (OpenAI) | `text-embedding-3-small` (OpenAI) |
| **Code Generation** | `gpt-4o` (OpenAI) | `anthropic/claude-sonnet-4.6` | `deepseek/deepseek-v4-pro` |
| **IDE Chat** | `HuggingFaceH4/zephyr-7b-beta` (HF) | `~anthropic/claude-haiku-latest` | `google/gemma-4-27b-it:free` |
| **IDE Code Edit** | `gpt-4o` (OpenAI) | `anthropic/claude-sonnet-4.6` | `deepseek/deepseek-v4-pro` |
