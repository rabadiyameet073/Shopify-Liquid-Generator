# Backend Services Reference Manual

This document provides a comprehensive overview of all files, classes, methods, and functions inside the `backend/services/` directory. These services handle Shopify section code generation, layout analysis, vector store indexing, local storage, zip packaging, pricing estimation, and sidebar chat functions.

---

## Table of Contents
1. [diff_service.py](#diff_servicepy)
2. [chunk_service.py](#chunk_servicepy)
3. [code_generation.py](#code_generationpy)
4. [cost_calculator.py](#cost_calculatorpy)
5. [editor_chat_service.py](#editor_chat_servicepy)
6. [image_description.py](#image_descriptionpy)
7. [learning_service.py](#learning_servicepy)
8. [llm_factory.py](#llm_factorypy)
9. [llm_retry.py](#llm_retrypy)
10. [llm_utils.py](#llm_utilspy)
11. [preview_context.py](#preview_contextpy)
12. [prompt_loader.py](#prompt_loaderpy)
13. [storage_service.py](#storage_servicepy)
14. [tag_service.py](#tag_servicepy)
15. [vector_service.py](#vector_servicepy)
16. [zip_handler.py](#zip_handlerpy)

---

## diff_service.py

Computes line-by-line unified diffs between the original AI generation and user-edited files. This diff serves as the training feedback signal for the vector database learning loop.

### `compute_diff`

```python
def compute_diff(
    original: dict[str, str],
    edited: dict[str, str]
) -> Tuple[str, str]:
```

*   **Description**: Computes the difference between original model output and user-edited files. It scans files that are modified, added, or deleted, structures them into unified diff formats, and returns the full diff string alongside plain-English improvement notes (including automatically detected CSS improvement patterns).
*   **Parameters**:
    *   `original`: A dictionary mapping relative file paths to their original content strings.
        *   *Example*: `{"sections/hero.liquid": "<h2>Hello World</h2>", "assets/hero.css": "h2 { color: red; }"}`
    *   `edited`: A dictionary mapping relative file paths to their edited/saved content strings.
        *   *Example*: `{"sections/hero.liquid": "<h2>Hello Shopify</h2>", "assets/hero.css": "h2 { color: var(--color-primary); min-height: 100px; }"}`
*   **Returns**: `Tuple[str, str]` containing:
    *   `diff_text`: Unified diff format string.
    *   `improvement_notes`: Summarized string of changes (e.g. `"1 file(s) modified. CSS improvements: hardcoded color → CSS variable, height → min-height."`).
*   **Logic**:
    1.  Calculates a set of all file paths across both dictionaries.
    2.  For added files (present in `edited` but not `original`), formats as a diff addition `+++ b/filepath`.
    3.  For deleted files (present in `original` but not `edited`), formats as a diff deletion `--- a/filepath`.
    4.  For modified files, uses `difflib.unified_diff` to extract line-by-line modifications.
    5.  If a modified file ends with `.css`, calls `_detect_css_patterns` to extract CSS pattern improvements.
    6.  Combines file statistics and detected patterns to formulate plain-English improvement notes.

### `_detect_css_patterns`

```python
def _detect_css_patterns(
    original_css: str,
    edited_css: str
) -> list[str]:
```

*   **Description**: A helper function that analyzes the original and edited CSS to detect common design improvements.
*   **Parameters**:
    *   `original_css`: Raw CSS string from the AI generator.
    *   `edited_css`: Raw CSS string edited by the user.
*   **Returns**: `list[str]` of detected patterns.
*   **Monitored Patterns**:
    *   `height → min-height`: Standalone `height` declaration replaced by `min-height`.
    *   `hardcoded color → CSS variable`: Hex codes replaced by `var(--...)`.
    *   `px units → relative units`: Pixel `px` values replaced by `rem`, `em`, `%`, `vw`, or `vh`.
    *   `removed !important`: Discarding `!important` overrides.

---

## chunk_service.py

Handles splitting the feedback signals (prompts, visual descriptions, tags, and diffs) into smaller, model-friendly text chunks to be embedded. It also produces LLM summaries of diff changes.

### `chunk_improvement_sources`

```python
def chunk_improvement_sources(
    diff_text: str,
    user_prompt: str,
    image_description: str,
    tags: list[str],
    improvement_summary: str,
    max_chunk_chars: int = 2000,
) -> List[str]:
```

*   **Description**: Combines the diff text and visual context into a structured format and splits it into chunked texts of a maximum character limit.
*   **Parameters**:
    *   `diff_text`: Full diff string computed from changes.
    *   `user_prompt`: The user's input query.
    *   `image_description`: Vision model description of the mock screenshot.
    *   `tags`: Category tags for the section.
    *   `improvement_summary`: High-level summary of modifications.
    *   `max_chunk_chars`: The character threshold to cut off chunks (defaults to `2000`).
*   **Returns**: `List[str]` of text chunks, each prefixed with a header specifying tags, prompt, and improvement summaries.
*   **Logic**:
    1.  Constructs a standard header.
    2.  If an image description is present, appends it as the first chunk.
    3.  Splits diff text by file headers (regex matching `--- a/` or `--- /dev/null`). If any file's diff exceeds `max_chunk_chars`, it is sub-chunked.
    4.  Ensures that if no diff is present, the improvement summary itself is wrapped as the fallback chunk.

### `generate_improvement_summary`

```python
async def generate_improvement_summary(
    diff_text: str,
    user_prompt: str,
    tags: list[str],
) -> Tuple[str, int, int]:
```

*   **Description**: Prompts Gemini or other code generation LLM to write a concise bulleted summary outlining what changed in the code diff and why it benefits merchants.
*   **Parameters**:
    *   `diff_text`: The code diff to summarize (truncated up to `12000` chars).
    *   `user_prompt`: The context prompt.
    *   `tags`: The tags assigned to the section.
*   **Returns**: `Tuple[str, int, int]` representing:
    *   `summary`: Bulleted summary string.
    *   `input_tokens`: Input tokens billed.
    *   `output_tokens`: Output tokens generated.

---

## code_generation.py

Generates complete Shopify theme sections from visual prompts, user requests, and retrieval-augmented (RAG) context.

### `generate_code`

```python
async def generate_code(
    image_desc: str,
    user_prompt: str,
    vector_context: str = "",
    section_image_desc: str = ""
) -> Tuple[dict[str, str], int, int]:
```

*   **Description**: Generates the Liquid, CSS, JSON schema, and optional JS code files based on input prompts and visual summaries.
*   **Parameters**:
    *   `image_desc`: Markdown analysis of the close-up component screenshot.
    *   `user_prompt`: The merchant's customization goals.
    *   `vector_context`: Similar past code corrections injected as RAG context.
    *   `section_image_desc`: Full-section contextual screenshot description.
*   **Returns**: `Tuple[dict[str, str], int, int]` containing:
    *   `files_dict`: Key-value pairs matching filepath (e.g. `"sections/card.liquid"`) to contents.
    *   `input_tokens`: Total LLM input token count.
    *   `output_tokens`: Total LLM output token count.
*   **Logic**:
    1.  Initializes LLM from the factory using the configured generation settings.
    2.  Loads the master system prompt rules.
    3.  Formats a structured human prompt and prepends the system instruction block.
    4.  Invokes LLM with backoff retry logic.
    5.  Parses generated codeblocks using `_parse_files_from_response`.
    6.  Validates and automatically attaches fallback metadata files: `meta/description.md` and `meta/tags.json`.

### `_parse_files_from_response`

```python
def _parse_files_from_response(
    response_text: str
) -> dict[str, str]:
```

*   **Description**: Extracts generated files from the raw LLM output text by matching multiple code-fence patterns (labeled fences, headings, bare paths).
*   **Parameters**:
    *   `response_text`: Raw text string returned by the LLM.
*   **Returns**: `dict[str, str]` mapping paths to contents.

### `_is_file_path`

```python
def _is_file_path(
    label: str
) -> bool:
```

*   **Description**: Helper to check if a code fence identifier is a file path (e.g. `sections/hero.liquid`) rather than a simple language name (e.g. `css`, `liquid`).
*   **Returns**: `bool`.

### `_load_system_prompt`

```python
def _load_system_prompt(
    version: str
) -> str:
```

*   **Description**: Shortcut loader to pull the Shopify Liquid rules prompt from configuration.

---

## cost_calculator.py

Provides the pricing logic for calculating model usage costs dynamically based on centralized pricing coefficients.

### `calculate_cost`

```python
def calculate_cost(
    model: str,
    input_tokens: int,
    output_tokens: int = 0
) -> float:
```

*   **Description**: Computes the approximate USD billing cost of an LLM invocation.
*   **Parameters**:
    *   `model`: Model identifier matching keys in the central `PRICING` dictionary.
    *   `input_tokens`: Count of input tokens consumed.
    *   `output_tokens`: Count of output tokens generated.
*   **Returns**: `float` representing USD cost, rounded to `6` decimal points.

### `get_supported_models`

```python
def get_supported_models() -> list[str]:
```

*   **Returns**: `list[str]` of configured model strings.

---

## editor_chat_service.py

Manages interactive IDE side-chat conversations. Uses a fast/free model for textual conversational prompts and a high-quality model (Gemini) with the master prompt to generate code edits (workspace patches).

### `modify_code_with_chat`

```python
async def modify_code_with_chat(
    files: Dict[str, str],
    active_file: str | None,
    instruction: str,
) -> Tuple[Dict[str, str], str, int, int]:
```

*   **Description**: Applies user requested code edits on top of the existing workspace. It issues a quick text answer explaining the plan and modifies code.
*   **Parameters**:
    *   `files`: Active files in the workspace (filepath → content).
    *   `active_file`: The currently open file in the user's editor (or `None`).
    *   `instruction`: The instruction entered by the user in the sidebar chat.
*   **Returns**: `Tuple[Dict[str, str], str, int, int]` containing:
    *   `updated_files`: Dictionary containing ONLY modified files with their updated code content.
    *   `message`: Conversational chat assistant text.
    *   `input_tokens`: Cumulative input tokens billed.
    *   `output_tokens`: Cumulative output tokens billed.
*   **Logic**:
    1.  Invokes HuggingFace (conversational model) to get a brief textual reply describing the action.
    2.  Invokes Gemini (`_gemini_code_patch`) with the current files, active file context, and the full developer rules prompt to extract code changes.
    3.  Merges results and returns output data.

### `_gemini_code_patch`

```python
async def _gemini_code_patch(
    files: Dict[str, str],
    active_file: str | None,
    instruction: str,
) -> Tuple[Dict[str, str], int, int]:
```

*   **Description**: Prompts Gemini with the workspace contents and instructions, returning parsed code updates.
*   **Parameters**:
    *   `files`: Dictionary of all files in workspace.
    *   `active_file`: Currently active file.
    *   `instruction`: Code instruction query.
*   **Returns**: `Tuple[Dict[str, str], int, int]` representing updated files and input/output tokens.

### `_huggingface_chat_reply`

```python
async def _huggingface_chat_reply(
    instruction: str,
    active_file: str | None,
    file_paths: list[str],
) -> Tuple[str, int, int]:
```

*   **Description**: Calls a conversational HuggingFace LLM to output a short textual confirmation.
*   **Parameters**:
    *   `instruction`: Code instruction query.
    *   `active_file`: Current file path open in editor.
    *   `file_paths`: List of all paths in project.
*   **Returns**: `Tuple[str, int, int]` containing the text reply and tokens.

### `_parse_json_patch`

```python
def _parse_json_patch(
    response_text: str
) -> Dict[str, str] | None:
```

*   **Description**: Standby JSON parser helper if Gemini responds with formatted JSON patches instead of standard markdown fences.
*   **Parameters**:
    *   `response_text`: Raw string content to parse.
*   **Returns**: `Dict[str, str]` or `None` if JSON parsing fails.

---

## image_description.py

Extracts design elements, colors, and layout schemas from visual images (component screenshot and section contextual screenshot) to output a structured description.

### `describe_image`

```python
async def describe_image(
    component_image: bytes,
    section_image: bytes | None = None,
    component_filename: str | None = None,
    section_filename: str | None = None,
) -> tuple[str, int, int]:
```

*   **Description**: Analyzes screenshots and returns layout descriptions.
*   **Parameters**:
    *   `component_image`: Close-up visual screenshot bytes.
    *   `section_image`: Optional full-section contextual screenshot bytes.
    *   `component_filename`: Filename of the component image.
    *   `section_filename`: Filename of the section image.
*   **Returns**: `tuple[str, int, int]` containing:
    *   `description_text`: Structured markdown layout details.
    *   `input_tokens`: Input tokens/image overhead.
    *   `output_tokens`: Output description tokens.

### `_huggingface_describe_image`

```python
async def _huggingface_describe_image(
    component_image: bytes,
    section_image: bytes | None = None,
    component_filename: str | None = None,
    section_filename: str | None = None,
) -> tuple[str, int, int]:
```

*   **Description**: Fallback image caption generator using HuggingFace Inference API's image-to-text model.
*   **Parameters**:
    *   `component_image`: Main component image bytes.
    *   `section_image`: Optional contextual image bytes.
    *   `component_filename`: Filename of the component image.
    *   `section_filename`: Filename of the section image.
*   **Returns**: `tuple[str, int, int]` containing caption output description and estimated tokens.

### `_vision_message`

```python
def _vision_message(
    text: str,
    component_image: bytes,
    section_image: bytes | None,
    component_filename: str | None = None,
    section_filename: str | None = None,
) -> HumanMessage:
```

*   **Description**: Builds base64 payload wrappers around screenshot media bytes in a format compatible with Google/Gemini or standard LangChain messages.
*   **Parameters**:
    *   `text`: Text prompt structure.
    *   `component_image`: Component image bytes.
    *   `section_image`: Optional section image bytes.
    *   `component_filename`: Filename of component.
    *   `section_filename`: Filename of section.
*   **Returns**: `HumanMessage` initialized with multimodal blocks.

### `_mime_for_image`

```python
def _mime_for_image(
    filename: str | None,
    image_bytes: bytes
) -> str:
```

*   **Description**: Detects MIME headers (`image/png`, `image/jpeg`, etc.) from extensions or signature byte magic.
*   **Parameters**:
    *   `filename`: Optional filename string.
    *   `image_bytes`: Raw image bytes.
*   **Returns**: `str` MIME type representation.

---

## learning_service.py

Implements the V3 Save-To-Model learning loop, summarizing changes, chunking documentation, computing embeddings, and saving context to both DB and Vector DB.

### `persist_improvement_learning`

```python
async def persist_improvement_learning(
    db: Session,
    job: Job,
    diff_text: str,
    diff_notes: str,
) -> tuple[str, int]:
```

*   **Description**: Executes feedback persistence pipeline on user-corrected code.
*   **Parameters**:
    *   `db`: Active SQLAlchemy database session.
    *   `job`: The Database Job object configuration.
    *   `diff_text`: Full unified diff text of the save.
    *   `diff_notes`: Automatic diff statistics.
*   **Returns**: `tuple[str, int]` representing:
    *   `final_summary`: The generated learning summary.
    *   `total_embedding_tokens`: Token counts billed for vector generation.
*   **Logic**:
    1.  Triggers `chunk_service.generate_improvement_summary` to write a plain-English modification summary.
    2.  Saves LLM billing records to the `CostLog` database table.
    3.  Breaks diff, user prompt, visual layouts, and summary into chunks using `chunk_service.chunk_improvement_sources`.
    4.  Iterates over chunks to embed (`vector_service.embed_and_store_chunk`) and write indexes to PGVector.
    5.  Appends metadata records in the `improvement_chunks` SQL table.

---

## llm_factory.py

A unified model loading factory. Instantiates Chat Models and Embeddings interfaces from LangChain wrappers depending on settings.

### Classes

#### `HuggingFaceEndpointWrapper` (subclass of `langchain_core.language_models.llms.LLM`)
*   Provides a LangChain-compatible wrapper for LLMs via the HuggingFace Inference API.
*   **Methods**:
    *   `_call(self, prompt: str, stop=None, run_manager=None, **kwargs) -> str`: Executes synchronous text generation.
    *   `async _acall(self, prompt: str, stop=None, run_manager=None, **kwargs) -> str`: Executes asynchronous text generation.
    *   `_llm_type(self) -> str`: Returns string `"huggingface_hub_inference"`.

#### `HuggingFaceEmbeddingsWrapper` (subclass of `langchain_core.embeddings.Embeddings`)
*   Provides a LangChain-compatible embeddings generator via HuggingFace's feature extraction endpoint.
*   **Methods**:
    *   `__init__(self, model_name: str, api_token: str)`: Initializes the wrap.
    *   `embed_documents(self, texts: List[str]) -> List[List[float]]`: Synchronously generates embeddings for a list of document strings.
    *   `embed_query(self, text: str) -> List[float]`: Generates an embedding vector for a single query string.
    *   `_embed_single(self, text: str) -> List[float]`: Internally executes a POST request to feature extraction endpoint, handling batch list flattening and mean pooling configurations.

#### `LLMFactory`
*   Main entry point to retrieve model drivers.
*   **Methods**:
    *   `get_chat_model(provider: str, model_name: str, temperature: float = 0.0)`: Instantiates and returns initialized chat models (`ChatGoogleGenerativeAI`, `ChatOpenAI`, `ChatAnthropic`, `HuggingFaceEndpointWrapper`).
    *   `get_huggingface_chat(model_name: str, temperature: float = 0.7)`: Instantiates standard custom Hugging Face wrappers.
    *   `get_embeddings(provider: str, model_name: str)`: Returns embedding generators (`GoogleGenerativeAIEmbeddings`, `OpenAIEmbeddings`, `HuggingFaceEmbeddingsWrapper`).

---

## llm_retry.py

Guards against transient API failures or rate limit errors by implementing automated retry limits.

### `invoke_with_rate_limit_retry`

```python
async def invoke_with_rate_limit_retry(
    call: Callable[[], Awaitable[T]],
    *,
    max_attempts: int = 3,
    base_delay_sec: float = 5.0,
) -> T:
```

*   **Description**: Retries an asynchronous function call if rate limit errors are caught.
*   **Parameters**:
    *   `call`: The awaitable task closure to run.
    *   `max_attempts`: Max retry attempts before failing (default `3`).
    *   `base_delay_sec`: The multiplier scale for exponential backoff (e.g., waits 5s, then 10s, then 20s).
*   **Returns**: The wrapped function result.
*   **Logic**:
    1.  Tries to execute the lambda.
    2.  If an exception is caught, calls `_is_rate_limit_error`.
    3.  If rate limited, delays execution using `asyncio.sleep` with exponential backoff before repeating.

### `_is_rate_limit_error`

```python
def _is_rate_limit_error(
    exc: BaseException
) -> bool:
```

*   **Description**: Inspects exception string for standard rate-limit triggers (e.g. `"429"`, `"quota"`, `"resourceexhausted"`).
*   **Parameters**:
    *   `exc`: Checked Exception instance.
*   **Returns**: `bool`.

---

## llm_utils.py

Provides cross-compatibility parser helpers to translate response states from different providers (OpenAI, Gemini, Anthropic, HuggingFace).

### `extract_text_content`

```python
def extract_text_content(
    content
) -> str:
```

*   **Description**: Converts standard and multimodal model response contents into clean, flattened string buffers.
*   **Parameters**:
    *   `content`: Response payload from model.
*   **Returns**: `str`.

### `extract_token_usage`

```python
def extract_token_usage(
    response
) -> tuple[int, int]:
```

*   **Description**: Safe lookup checking metadata attributes to parse the model's precise input and output token consumption.
*   **Parameters**:
    *   `response`: LangChain `AIMessage` or standard response instance.
*   **Returns**: `tuple[int, int]` representing input and output token counts.

---

## preview_context.py

Parses a standard Shopify section's `schema.json` configuration and generates structured mock values to let the frontend render mock preview states using LiquidJS.

### `generate_preview_context`

```python
def generate_preview_context(
    schema_json: str
) -> dict:
```

*   **Description**: Generates preview contexts for rendering liquid blocks.
*   **Parameters**:
    *   `schema_json`: Shopify JSON schema configuration contents.
*   **Returns**: A mock render context matching standard parameters:
    ```json
    {
      "section": {
        "settings": { ... },
        "id": "preview",
        "blocks": [ ... ]
      }
    }
    ```
*   **Logic**:
    1.  Loads JSON schema.
    2.  Iterates over settings, matching IDs to simulated values using `_get_mock_value` (skips cosmetic markers like headers).
    3.  Evaluates schema block configurations to pre-fill blocks with appropriate attributes.

### `_get_mock_value`

```python
def _get_mock_value(
    setting: dict
) -> Any:
```

*   **Description**: Returns mock defaults (such as mid-points for range numbers, first items for dropdown selectors, generic text tags, or specific color schemes).
*   **Parameters**:
    *   `setting`: Setting configuration dictionary.
*   **Returns**: Mock value type corresponding to standard Shopify schemas.

---

## prompt_loader.py

Retrieves and caches versioned system prompt configurations from the `backend/prompts/` directory.

### `load_prompt_file`

```python
def load_prompt_file(
    filename: str,
    *,
    fallback: str = ""
) -> str:
```

*   **Description**: Reads prompt markdown files from disk and caches them in memory (`_cache`) to avoid repeated filesystem I/O operations.
*   **Parameters**:
    *   `filename`: Path name inside `backend/prompts`.
    *   `fallback`: Optional default value if file is missing.
*   **Returns**: `str` representing loaded instructions.

### `load_image_description_prompt`

```python
def load_image_description_prompt() -> str:
```

*   **Description**: Returns instructions for screen descriptions.
*   **Returns**: `str`.

### `load_master_prompt`

```python
def load_master_prompt(
    version: str = "v2_0"
) -> str:
```

*   **Description**: Returns developer instructions rules file (`shopify-liquid-master-prompt-{version}.md`).
*   **Parameters**:
    *   `version`: Rule prompt version code string.
*   **Returns**: `str`.

---

## storage_service.py

Implements the file structure manager for jobs. Handles reading and writing directories, inputs, edits, outputs, and ZIPs.

All paths are resolved relative to `Storage/jobs/{job_id}/`.

```
Storage/jobs/{job_id}/
  ├── input/              — uploaded images (component_image, section_image)
  ├── model_output/       — AI-generated files (sections/, assets/, schema/, meta/)
  ├── user_output/        — user-edited files (after save-to-model)
  ├── model_zip.zip       — ZIP of AI-generated code (IMMUTABLE)
  └── user_zip.zip        — ZIP of user-edited code (overwritten on re-save)
```

### `_job_path`

```python
def _job_path(
    job_id: str,
    *parts: str
) -> str:
```

*   **Description**: Builds an absolute path inside a job's folder structure.
*   **Parameters**:
    *   `job_id`: Target job identifier.
    *   `*parts`: Sub-folders or filename path identifiers.
*   **Returns**: `str` representing the resolved absolute path.

### `create_job_dirs`

```python
def create_job_dirs(
    job_id: str
) -> str:
```

*   **Description**: Creates the full subdirectory structure for a new job folder.
*   **Parameters**:
    *   `job_id`: Target job identifier.
*   **Returns**: `str` (the resolved job folder root path).

### `delete_job`

```python
def delete_job(
    job_id: str
):
```

*   **Description**: Cleans up all files and deletes the target job folder.
*   **Parameters**:
    *   `job_id`: Job ID.

### `save_file`

```python
def save_file(
    job_id: str,
    relative_path: str,
    file_bytes: bytes
):
```

*   **Description**: Saves raw file bytes to a path inside the job's directory.
*   **Parameters**:
    *   `job_id`: Target job ID.
    *   `relative_path`: Target subdirectory/file destination.
    *   `file_bytes`: Raw byte stream to write.

### `read_file`

```python
def read_file(
    job_id: str,
    relative_path: str
) -> bytes:
```

*   **Description**: Reads raw file bytes from inside the job directory.
*   **Parameters**:
    *   `job_id`: Job ID.
    *   `relative_path`: Relative file path.
*   **Returns**: `bytes`.
*   **Raises**: `FileNotFoundError` if the file doesn't exist.

### `delete_file`

```python
def delete_file(
    job_id: str,
    relative_path: str
):
```

*   **Description**: Deletes a single file inside the job directory.
*   **Parameters**:
    *   `job_id`: Job ID.
    *   `relative_path`: File location path.

### `file_exists`

```python
def file_exists(
    job_id: str,
    relative_path: str
) -> bool:
```

*   **Description**: Checks if a file exists inside the job folder.
*   **Parameters**:
    *   `job_id`: Job ID.
    *   `relative_path`: File location path.
*   **Returns**: `bool`.

### `save_component_image`

```python
def save_component_image(
    job_id: str,
    filename: str,
    image_bytes: bytes
):
```

*   **Description**: Writes the component screenshot to `input/` directory.
*   **Parameters**:
    *   `job_id`: Job ID.
    *   `filename`: Destination filename.
    *   `image_bytes`: Image file bytes.

### `save_section_image`

```python
def save_section_image(
    job_id: str,
    filename: str,
    image_bytes: bytes
):
```

*   **Description**: Writes the full contextual section screenshot to `input/` directory.
*   **Parameters**:
    *   `job_id`: Job ID.
    *   `filename`: Destination filename.
    *   `image_bytes`: Image file bytes.

### `save_model_zip`

```python
def save_model_zip(
    job_id: str,
    zip_bytes: bytes
):
```

*   **Description**: Saves the initial immutable ZIP generated by the model.
*   **Parameters**:
    *   `job_id`: Job ID.
    *   `zip_bytes`: Compressed zip archive bytes.
*   **Raises**: `FileExistsError` if the model zip was already saved.

### `save_user_zip`

```python
def save_user_zip(
    job_id: str,
    zip_bytes: bytes
):
```

*   **Description**: Saves the user-edited ZIP (always overwrites).
*   **Parameters**:
    *   `job_id`: Job ID.
    *   `zip_bytes`: Compressed zip archive bytes.

### `read_model_zip`

```python
def read_model_zip(
    job_id: str
) -> bytes:
```

*   **Description**: Reads raw zip bytes for the initial generation archive.
*   **Parameters**:
    *   `job_id`: Job ID.
*   **Returns**: `bytes`.

### `read_user_zip`

```python
def read_user_zip(
    job_id: str
) -> bytes:
```

*   **Description**: Reads raw zip bytes for the user-edited archive.
*   **Parameters**:
    *   `job_id`: Job ID.
*   **Returns**: `bytes`.

### `save_model_output_files`

```python
def save_model_output_files(
    job_id: str,
    files_dict: dict[str, str]
):
```

*   **Description**: Writes generated codebase files dictionary to disk under the job's `model_output/` subdirectory.
*   **Parameters**:
    *   `job_id`: Job ID.
    *   `files_dict`: Mapping of path to source string content.

### `read_model_output_files`

```python
def read_model_output_files(
    job_id: str
) -> dict[str, str]:
```

*   **Description**: Reads all codebase files present in the `model_output/` directory into a flat dictionary.
*   **Parameters**:
    *   `job_id`: Job ID.
*   **Returns**: `dict[str, str]` mapping paths to contents.

### `read_user_output_files`

```python
def read_user_output_files(
    job_id: str
) -> dict[str, str]:
```

*   **Description**: Reads all codebase files present in the `user_output/` directory into a flat dictionary.
*   **Parameters**:
    *   `job_id`: Job ID.
*   **Returns**: `dict[str, str]` mapping paths to contents.

### `has_user_output`

```python
def has_user_output(
    job_id: str
) -> bool:
```

*   **Description**: Checks if user edits (either loose files under `user_output/` or `user_zip.zip`) exist.
*   **Parameters**:
    *   `job_id`: Job ID.
*   **Returns**: `bool`.

### `read_job_files_for_editor`

```python
def read_job_files_for_editor(
    job_id: str
) -> dict[str, str]:
```

*   **Description**: Loads files for the workspace code editor.
*   **Parameters**:
    *   `job_id`: Job ID.
*   **Returns**: `dict[str, str]` containing files mapping.
*   **Resolution Order**:
    1.  Loose files in `user_output/`.
    2.  Extracted files from `user_zip.zip`.
    3.  Loose files in `model_output/`.
    4.  Extracted files from `model_zip.zip`.

### `save_user_output_files`

```python
def save_user_output_files(
    job_id: str,
    files_dict: dict[str, str]
):
```

*   **Description**: Saves user edits directly into loose files inside `user_output/`.
*   **Parameters**:
    *   `job_id`: Job ID.
    *   `files_dict`: Code dictionary to save.

---

## tag_service.py

Determines tags using direct keyword matching and cosine semantic similarity between model prompts and candidate tags.

### `generate_tags`

```python
async def generate_tags(
    user_prompt: str,
    image_description: str
) -> tuple[List[Tuple[str, float]], int]:
```

*   **Description**: Analyzes input criteria and matches tags from a predefined checklist of `CANDIDATE_TAGS`.
*   **Parameters**:
    *   `user_prompt`: The merchant's instruction string.
    *   `image_description`: Vision model description.
*   **Returns**: `tuple[List[Tuple[str, float]], int]` containing:
    *   A list of `(tag, similarity_score)` tuples, sorted by score descending.
    *   An estimated token cost.
*   **Logic**:
    1.  Combines prompt and image description.
    2.  Scans for direct literal matches against the standard `CANDIDATE_TAGS` list (automatically assigning a score of `1.0`).
    3.  For remaining unmatched tags, generates semantic embeddings and calculates cosine similarity.
    4.  Filters out tags with similarity below `0.35`.
    5.  Ensures a fallback tag of `{"section": 1.0}` is included if no other tags are matched.

### `_cosine_similarity`

```python
def _cosine_similarity(
    vec1: List[float],
    vec2: List[float]
) -> float:
```

*   **Description**: Calculates the cosine similarity (dot product of normalized vectors) between two embedding vectors.
*   **Parameters**:
    *   `vec1`: Primary vector list.
    *   `vec2`: Secondary vector list.
*   **Returns**: `float` similarity score ranging from `-1.0` to `1.0`.

### `_estimate_embed_tokens`

```python
def _estimate_embed_tokens(
    text: str,
    embed_calls: int
) -> int:
```

*   **Description**: Estimates total embedding token count.
*   **Parameters**:
    *   `text`: Combined content string.
    *   `embed_calls`: Number of API calls issued to generate vectors.
*   **Returns**: `int` estimated token usage.

---

## vector_service.py

Manages connection pools, text embedding calculations, document archiving, and semantic context retrieval using PostgreSQL's `pgvector` extension.

### `fetch_context`

```python
async def fetch_context(
    text: str,
    tags: list[str] = None,
    top_k: int = 3
) -> Tuple[str, int]:
```

*   **Description**: Queries PGVector for similar past code corrections and formats them into RAG context.
*   **Parameters**:
    *   `text`: The query text to search for (usually the current user prompt).
    *   `tags`: Category tags to filter the similarity search.
    *   `top_k`: Number of documents to fetch (default `3`).
*   **Returns**: `Tuple[str, int]` containing:
    *   `context_string`: Formatted string of past code changes (e.g. `### Correction 1: ... \n ```diff\n ... ````).
    *   `input_tokens`: The token count of the search query.

### `embed_and_store`

```python
async def embed_and_store(
    diff_text: str,
    job_id: str,
    tags: list[str],
    improvement_notes: str,
) -> tuple[int, list[float]]:
```

*   **Description**: Generates text embeddings for raw diff logs and archives them in the PGVector store with metadata.
*   **Parameters**:
    *   `diff_text`: Full unified diff text.
    *   `job_id`: Job ID.
    *   `tags`: Assigned tag strings.
    *   `improvement_notes`: Summary string of changes.
*   **Returns**: `tuple[int, list[float]]` containing the embedding token count and the generated float vector.

### `embed_and_store_chunk`

```python
async def embed_and_store_chunk(
    chunk_text: str,
    job_id: str,
    tags: list[str],
    improvement_notes: str,
) -> tuple[int, list[float]]:
```

*   **Description**: Wrapper pointing directly to `embed_and_store` for individual chunks.
*   **Parameters**:
    *   `chunk_text`: Content snippet.
    *   `job_id`: Associated job identifier.
    *   `tags`: Category labels list.
    *   `improvement_notes`: Modification summary.
*   **Returns**: `tuple[int, list[float]]` (token cost and embedding floats).

### `embed_text`

```python
async def embed_text(
    text: str
) -> Tuple[list[float], int]:
```

*   **Description**: Invokes the embedding model (e.g. `text-embedding-3-small` or HuggingFace embeddings) and returns `(vector, token_count)`.
*   **Parameters**:
    *   `text`: Content string to embed.
*   **Returns**: `Tuple[list[float], int]`.

### `_get_vector_store`

```python
def _get_vector_store() -> "PGVector | None":
```

*   **Description**: Lazily initializes connection pools and creates a LangChain-postgres PGVector store. Uses the configured database connection URL, mapping it to SQLAlchemy connection engines. Returns `None` if PGVector packages or connection configurations are unavailable.
*   **Returns**: PGVector instance or `None`.

### `_count_tokens`

```python
def _count_tokens(
    text: str,
    model: str = "text-embedding-3-small"
) -> int:
```

*   **Description**: Helper function to estimate or extract accurate token counts using `tiktoken`. Falls back to approximate character calculations if non-tiktoken models (like HuggingFace embeddings) are passed.
*   **Parameters**:
    *   `text`: Target string content.
    *   `model`: Embedding model identifier.
*   **Returns**: `int` token count.

---

## zip_handler.py

Creates, extracts, and validates ZIP archives that follow the expected folder structures required by the Shopify theme platform.

### `create_zip`

```python
def create_zip(
    files: dict[str, str]
) -> bytes:
```

*   **Description**: Compresses a dictionary of code files into a ZIP archive buffer.
*   **Parameters**:
    *   `files`: Dictionary of relative filepaths to file content strings.
*   **Returns**: Raw ZIP archive bytes.

### `extract_zip`

```python
def extract_zip(
    zip_bytes: bytes
) -> dict[str, str]:
```

*   **Description**: Extracts file paths and content strings from a ZIP buffer, skipping directories, system paths (e.g. `__MACOSX`), and non-text binary files.
*   **Parameters**:
    *   `zip_bytes`: Raw ZIP bytes.
*   **Returns**: Dictionary of relative filepaths to text contents.

### `validate_zip_structure`

```python
def validate_zip_structure(
    files: dict[str, str]
) -> list[str]:
```

*   **Description**: Checks if a given collection of files adheres to standard Shopify section themes and folders structure.
*   **Parameters**:
    *   `files`: Dictionary of paths and contents.
*   **Returns**: `list[str]` containing warning strings. Empty list indicates clean validation.
*   **Rules Checked**:
    *   Must contain at least one `.liquid` file.
    *   Must contain a `sections/` folder.
    *   Warns if unexpected top-level folder names are encountered (allowed folders are `sections`, `assets`, `snippets`, `schema`, `meta`).
