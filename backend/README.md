# Project structure and request flow

This guide describes the repository tree, the purpose of its folders and files, the main functions and methods, and how a spoken question becomes an answer. It covers the repository root even though this guide lives in `backend/README.md`.

## 1. Complete source tree

Generated databases, uploaded PDFs, and the persisted Chroma index are runtime artifacts created under `backend/` according to settings; they are not source files in this tree.

```text
rag-document-assistant/
├── .gitignore
├── frontend/
│   ├── README.md
│   ├── index.html
│   ├── main.js
│   ├── server.py
│   └── style.css
└── backend/
    ├── README.md
    ├── requirements.txt
    └── app/
        ├── __init__.py
        ├── main.py
        ├── adapters/
        │   ├── __init__.py
        │   ├── ai/
        │   │   ├── __init__.py
        │   │   ├── gemini_answer_generator.py
        │   │   ├── gemini_embedding_adapter.py
        │   │   ├── sarvam_speech_to_text_adapter.py
        │   │   └── sarvam_text_to_speech_adapter.py
        │   ├── document_processing/
        │   │   ├── __init__.py
        │   │   ├── pdf_document_processor.py
        │   │   ├── pdf_text_extractor.py
        │   │   └── text_chunker.py
        │   ├── persistence/
        │   │   ├── __init__.py
        │   │   ├── chroma_vector_store.py
        │   │   ├── document_model.py
        │   │   └── sqlalchemy_document_repository.py
        │   ├── retrieval/
        │   │   ├── __init__.py
        │   │   └── vector_store_document_retriever.py
        │   └── storage/
        │       ├── __init__.py
        │       └── local_document_storage.py
        ├── api/
        │   ├── __init__.py
        │   ├── dependencies/
        │   │   ├── __init__.py
        │   │   ├── database.py
        │   │   ├── document_processing.py
        │   │   ├── document_repository.py
        │   │   ├── question.py
        │   │   └── voice.py
        │   ├── routes/
        │   │   ├── __init__.py
        │   │   ├── documents.py
        │   │   ├── questions.py
        │   │   ├── voice.py
        │   │   └── voice_stream.py
        │   └── schemas/
        │       ├── __init__.py
        │       ├── answer.py
        │       ├── document.py
        │       ├── question.py
        │       └── voice.py
        ├── application/
        │   ├── __init__.py
        │   ├── dtos/
        │   │   ├── __init__.py
        │   │   ├── answer_response.py
        │   │   ├── document_chunk.py
        │   │   └── retrieved_chunk.py
        │   ├── ports/
        │   │   ├── __init__.py
        │   │   ├── answer_generator.py
        │   │   ├── document_processor.py
        │   │   ├── document_repository.py
        │   │   ├── document_retriever.py
        │   │   ├── document_storage.py
        │   │   ├── embedding_generator.py
        │   │   ├── speech_to_text.py
        │   │   ├── text_to_speech.py
        │   │   └── vector_store.py
        │   └── use_cases/
        │       ├── __init__.py
        │       ├── ask_question.py
        │       ├── ask_voice_question.py
        │       ├── delete_document.py
        │       ├── get_document.py
        │       ├── list_documents.py
        │       ├── process_document.py
        │       └── upload_document.py
        ├── domain/
        │   ├── __init__.py
        │   ├── entities/
        │   │   ├── __init__.py
        │   │   └── document.py
        │   ├── exceptions/
        │   │   ├── __init__.py
        │   │   ├── base.py
        │   │   └── document_exceptions.py
        │   └── value_objects/
        │       ├── __init__.py
        │       ├── document_content_type.py
        │       └── file_size.py
        └── infrastructure/
            ├── __init__.py
            ├── chroma.py
            ├── database.py
            ├── database_initializer.py
            ├── settings.py
            ├── ai/
            │   ├── __init__.py
            │   ├── gemini_client.py
            │   └── sarvam_client.py
            └── memory/
                ├── __init__.py
                ├── conversation_checkpointer.py
                ├── conversation_memory_service.py
                └── conversation_state.py
```

## 2. Root and top-level folders

| Path | Purpose |
| --- | --- |
| `.gitignore` | Excludes local secrets and generated databases, indexes, uploads, and other untracked runtime files. |
| `frontend/` | Browser UI and local static-file/API/WebSocket proxy server. Its run instructions are in [frontend/README.md](../frontend/README.md). |
| `backend/` | FastAPI app, Python dependencies, and this architecture guide. |
| `backend/requirements.txt` | Python packages for the API, AI providers, vector search, and persistence. |
| `backend/app/` | Application source. `main.py` creates FastAPI and registers endpoint routers. |

The backend separates core business types (`domain/`), workflows and interfaces (`application/`), concrete integrations (`adapters/`), runtime configuration (`infrastructure/`), and HTTP/WebSocket endpoints (`api/`).

## 3. Backend files and callable responsibilities

### `backend/app/` startup

- `__init__.py`: Python package marker; no runtime functions.
- `main.py`: creates the FastAPI `app`, registers question, document, uploaded-voice, and live-voice routers. `lifespan(app)` creates SQL tables, initializes the conversation checkpointer in app state, and closes it on shutdown.

### `backend/app/api/`

#### `api/routes/` — endpoint handlers

- `documents.py`: `upload_document(...)` validates a PDF, stores its bytes and metadata, processes it into searchable chunks, and returns document status and chunk count. Route: `POST /api/v1/documents/upload`.
- `questions.py`: `ask_question(...)` passes a question and conversation ID to conversation memory and returns an answer with citations. Route: `POST /api/v1/questions/`.
- `voice.py`: `ask_voice_question(...)` accepts a complete audio upload, runs batch speech-to-text, question-answering, and text-to-speech, and returns transcript, answer, sources, and encoded audio. Route: `POST /api/v1/voice/ask`.
- `voice_stream.py`: `stream_voice(websocket)` accepts `/api/v1/voice/stream`, opens Sarvam realtime transcription, forwards microphone audio, and returns partial/final transcript, error, and session-ended events. An `end` event from the browser ends the Sarvam stream.
- `routes/__init__.py`: package marker; no runtime functions.

#### `api/schemas/` — request and response models

- `question.py`: `QuestionRequest` validates a nonempty question and generates a conversation UUID if omitted.
- `answer.py`: `RetrievedChunkResponse` represents a cited passage; `AnswerResponseSchema` represents answer, conversation ID, and citations.
- `document.py`: `DocumentUploadResponse` describes uploaded document metadata and processing results.
- `voice.py`: `VoiceQuestionResponseSchema` describes the batch voice response, including transcript and synthesized audio.
- `schemas/__init__.py` and `api/__init__.py`: package markers; no runtime functions.

#### `api/dependencies/` — construct services for route handlers

- `database.py`: `get_db_session()` yields a SQLAlchemy session and closes it after the request.
- `document_repository.py`: `get_document_repository(session)` wraps the request session in `SQLAlchemyDocumentRepository`.
- `document_processing.py`: `get_document_storage()` constructs local upload storage; `get_document_processor()` wires PDF extraction, chunking, Gemini embeddings, and Chroma; `get_upload_document_use_case(...)` and `get_process_document_use_case(...)` build document workflows.
- `question.py`: `get_ask_question_use_case()` wires Gemini, embeddings, Chroma retrieval, and answer generation; `get_conversation_memory_service(...)` combines that use case with the app's persistent checkpointer.
- `voice.py`: `get_speech_to_text()` and `get_text_to_speech()` construct Sarvam adapters; `get_ask_voice_question_use_case()` wires the batch audio workflow.
- `dependencies/__init__.py`: package marker; no runtime functions.

### `backend/app/application/`

#### `application/use_cases/` — application workflows

- `ask_question.py`: `AskQuestionUseCase.__init__(...)` stores a retriever and answer generator. `execute(question, conversation_history)` validates input, retrieves up to four passages, returns a no-match response if none exist, or generates an answer from the passages.
- `ask_voice_question.py`: `AskVoiceQuestionUseCase.__init__(...)` stores speech-to-text, question-answering, and text-to-speech services. `execute(audio, filename, language_code)` transcribes uploaded audio, gets a document answer, synthesizes speech, and returns transcript, answer, audio, and sources.
- `upload_document.py`: `UploadDocumentUseCase.__init__(...)` stores repository and storage interfaces. `execute(file_content, filename, content_type)` validates metadata, saves the file, creates a domain document, and persists it.
- `process_document.py`: `ProcessDocumentUseCase.__init__(...)` stores repository and processor interfaces. `execute(document_id)` marks the document processing, indexes it, and marks it completed or failed.
- `get_document.py`: `GetDocumentUseCase.__init__(repository)` stores the repository; `execute(document_id)` returns the document or raises `DocumentNotFoundException`.
- `list_documents.py`: `ListDocumentsUseCase.__init__(repository)` stores the repository; `execute()` returns all documents.
- `delete_document.py`: `DeleteDocumentUseCase.__init__(...)` stores repository, storage, and processor interfaces; `execute(document_id)` removes vector data, metadata, and the stored PDF, or raises if missing.
- `use_cases/__init__.py` and `application/__init__.py`: package markers; no runtime functions.

#### `application/ports/` — interfaces for replaceable integrations

Each file defines an abstract base class; its methods are contracts implemented by adapters.

- `answer_generator.py`: `AnswerGenerator.generate(question, context, conversation_history)` creates an answer from retrieved passages.
- `document_processor.py`: `DocumentProcessor.process(document_id, file_path)` indexes a document; `delete_vectors(document_id)` removes its passages.
- `document_repository.py`: `DocumentRepository.save`, `get_by_id`, `get_all`, and `delete` persist document entities.
- `document_retriever.py`: `DocumentRetriever.retrieve(query, top_k)` finds relevant passages.
- `document_storage.py`: `DocumentStorage.save`, `delete`, and `exists` manage uploaded bytes.
- `embedding_generator.py`: `EmbeddingGenerator.embed_documents` embeds passages; `embed_query` embeds a search query.
- `speech_to_text.py`: `SpeechToText.transcribe(audio, filename)` turns uploaded audio into text.
- `text_to_speech.py`: `TextToSpeech.synthesize(text, language_code)` creates audio bytes from text.
- `vector_store.py`: `VectorStore.add_chunks`, `search`, and `delete_by_document_id` store and query vectorized passages.
- `ports/__init__.py`: package marker; no runtime functions.

#### `application/dtos/` — data structures shared by workflows

- `answer_response.py`: `AnswerResponse` carries answer text and retrieved sources.
- `retrieved_chunk.py`: `RetrievedChunk` carries passage text and document/page metadata.
- `document_chunk.py`: `DocumentChunk` carries a passage plus indexing metadata.
- `dtos/__init__.py`: package marker; no runtime functions.

### `backend/app/domain/` — core business types

- `entities/document.py`: `DocumentStatus` lists pending, processing, completed, and failed states. `Document.create(...)` builds a document with a UUID and upload time; `mark_as_processing()`, `mark_as_completed()`, and `mark_as_failed()` change its status; `__post_init__()` validates its fields.
- `value_objects/file_size.py`: `FileSize.__post_init__()` validates a positive integer byte count; `kilobytes` and `megabytes` convert its size.
- `value_objects/document_content_type.py`: `DocumentContentType.__post_init__()` allows PDFs only; `pdf()` constructs the supported type.
- `exceptions/base.py`: `DomainException` is the base for domain errors.
- `exceptions/document_exceptions.py`: `InvalidDocumentException`, `DocumentNotFoundException`, `DocumentProcessingException`, and `DuplicateDocumentException` identify document failures.
- `entities/__init__.py`, `value_objects/__init__.py`, `exceptions/__init__.py`, and `domain/__init__.py`: package markers; no runtime functions.

### `backend/app/adapters/` — concrete integrations

#### `adapters/ai/`

- `gemini_answer_generator.py`: `GeminiAnswerGenerator.__init__(client)` stores the client; `generate(question, context, conversation_history)` builds a source-grounded prompt, calls Gemini, and returns answer text.
- `gemini_embedding_adapter.py`: `GeminiEmbeddingAdapter.__init__(client)` stores the client; `embed_documents(texts)` embeds document batches; `embed_query(text)` embeds one query.
- `sarvam_speech_to_text_adapter.py`: `SarvamSpeechToTextAdapter.__init__(client)` stores the client; `transcribe(audio, filename)` calls Sarvam batch transcription and returns text.
- `sarvam_text_to_speech_adapter.py`: `SarvamTextToSpeechAdapter.__init__(client)` stores the client; `synthesize(text, language_code)` asks Sarvam for speech and decodes the audio bytes.
- `ai/__init__.py` and `adapters/__init__.py`: package markers; no runtime functions.

#### `adapters/document_processing/`

- `pdf_text_extractor.py`: `PDFTextExtractor.extract(file_path)` extracts text from each PDF page.
- `text_chunker.py`: `TextChunker.__init__(chunk_size, chunk_overlap)` validates chunk settings; `split(text)` returns overlapping text windows.
- `pdf_document_processor.py`: `PDFDocumentProcessor.__init__(...)` receives extraction, chunking, embedding, and vector-store components; `process(document_id, file_path)` extracts, chunks, embeds, and indexes a PDF; `delete_vectors(document_id)` clears its passages from the index.
- `document_processing/__init__.py`: package marker; no runtime functions.

#### `adapters/persistence/`

- `document_model.py`: `DocumentModel` maps document metadata to a SQLAlchemy table.
- `sqlalchemy_document_repository.py`: `SQLAlchemyDocumentRepository.__init__(session)` stores the session; `_to_domain(model)` converts a row to a domain entity; `save`, `get_by_id`, `get_all`, and `delete` implement persistence.
- `chroma_vector_store.py`: `ChromaVectorStore.__init__(persist_directory, collection_name)` opens a persistent collection; `add_chunks(...)` stores passages and metadata; `search(query_embedding, top_k)` returns matching `RetrievedChunk`s; `delete_by_document_id(document_id)` removes one document's vectors.
- `persistence/__init__.py`: package marker; no runtime functions.

#### `adapters/retrieval/` and `adapters/storage/`

- `vector_store_document_retriever.py`: `VectorStoreDocumentRetriever.__init__(...)` receives embedding and vector-store implementations; `retrieve(query, top_k)` embeds the query and searches the store.
- `local_document_storage.py`: `LocalDocumentStorage.__init__(storage_directory)` prepares the directory; `save(file_content, filename)` writes bytes under a generated name; `delete(file_path)` removes a file; `exists(file_path)` checks for it.
- `retrieval/__init__.py` and `storage/__init__.py`: package markers; no runtime functions.

### `backend/app/infrastructure/` — runtime setup and shared services

- `settings.py`: `Settings` loads API keys and database, index, and upload paths from environment or `.env`; `settings` is the configured instance.
- `database.py`: configures SQLAlchemy's engine, session factory, and declarative `Base`.
- `database_initializer.py`: `create_tables()` creates missing SQL tables for imported models.
- `chroma.py`: shared Chroma setup helper; current dependency factories construct `ChromaVectorStore` directly.
- `ai/gemini_client.py`: `create_gemini_client()` builds a Gemini SDK client from settings.
- `ai/sarvam_client.py`: `get_sarvam_client()` builds the synchronous Sarvam client; `get_async_sarvam_client()` builds the async client used by realtime STT.
- `memory/conversation_checkpointer.py`: `ConversationCheckpointer.__init__()` initializes state; `initialize()` opens SQLite and configures LangGraph's saver; `close()` closes the connection.
- `memory/conversation_state.py`: `ConversationState` defines graph state fields for question, answer, messages, and sources.
- `memory/conversation_memory_service.py`: `ConversationMemoryService.__init__(...)` builds the LangGraph workflow; `answer_question(state)` forms recent history, invokes question-answering, and appends messages; `ask(question, conversation_id)` runs the graph with a persistent conversation thread ID and returns an `AnswerResponse`.
- `infrastructure/__init__.py`, `infrastructure/ai/__init__.py`, and `infrastructure/memory/__init__.py`: package markers; no runtime functions.

### `frontend/` — user interface and local development server

- `index.html`: page structure, chat composer, voice toggle, send arrow, upload controls, and status areas.
- `style.css`: layout, responsive behavior, chat styles, and recording indicator styles.
- `main.js`: `$()` selects UI elements. `encodePcm16Base64()` converts microphone audio to 16 kHz PCM; `connectLiveStt()` opens the WebSocket and handles transcript events; `startLiveStt()`, `stopLiveStt()`, and `finishLiveStt()` control recording. `showToast()`, `formatSize()`, `safeText()`, and `documentStatus()` support UI feedback and rendering. `renderDocuments()` and `loadExistingDocuments()` populate the document list; `uploadFile()` uploads PDFs. `stopAnswerAudio()` and `audioDataUrl()` handle audio playback; `addMessage()` and `addLoading()` render chat messages; `askQuestion()` posts a question and displays its response. Event listeners connect these operations to the composer, voice button, keyboard, upload controls, and navigation.
- `server.py`: `get_database_path()` locates the document database. `FrontendHandler._proxy_api()` forwards ordinary HTTP API calls; `_proxy_websocket()` tunnels WebSocket upgrades to FastAPI; `_list_documents()` returns saved document metadata; `do_GET()` routes metadata/API/static requests; `do_POST()` forwards API posts. Running this file starts the local server. `BACKEND_URL`, `FRONTEND_HOST`, and `FRONTEND_PORT` configure addresses.
- `README.md`: frontend startup and proxy instructions.

## 4. Voice input to answer: end-to-end overview

The current voice button performs live dictation. Stopping it does not submit automatically: the transcript stays editable, and the user presses the arrow to ask the question.

```text
frontend/index.html — voice toggle
  ↓ click
frontend/main.js — startLiveStt()
  Browser microphone → 16 kHz PCM audio frames
  ↓ WebSocket /api/v1/voice/stream
frontend/server.py — _proxy_websocket() (when served through this server)
  ↓ forwards WebSocket to backend
backend/app/main.py — registers voice_stream_router
  ↓
backend/app/api/routes/voice_stream.py — stream_voice()
  ↔ Sarvam realtime STT: partial and final transcript events
  ↓
frontend/main.js — connectLiveStt() updates the question textarea
  User stops recording, reviews/edits transcript, and presses arrow
  ↓ POST /api/v1/questions/
backend/app/api/routes/questions.py — ask_question()
  ↓
backend/app/api/dependencies/question.py — get_conversation_memory_service()
  ↓
backend/app/infrastructure/memory/conversation_memory_service.py — ask()
  LangGraph invokes answer_question()
  ↓
backend/app/application/use_cases/ask_question.py — execute()
  ↓
GeminiEmbeddingAdapter → VectorStoreDocumentRetriever → ChromaVectorStore
  Matching passages → GeminiAnswerGenerator
  ↓
Answer and citations returned to frontend/main.js — askQuestion()
```

### What happens at each stage

1. **Start recording:** `startLiveStt()` requests microphone access, `connectLiveStt()` opens the WebSocket, and the audio processor sends base64 PCM frames. If the page is served by `frontend/server.py`, that server forwards the WebSocket to FastAPI.
2. **Transcribe:** `stream_voice()` connects to Sarvam realtime STT and relays incoming audio. Partial and final transcript events travel back on the same socket and update the text area.
3. **Stop and review:** the second voice-button click stops microphone capture and sends the `end` event. The backend ends the Sarvam session and relays final transcript events. The text remains editable in the composer.
4. **Submit the question:** the arrow sends the transcript to `POST /api/v1/questions/`. The route gets a conversation-aware service through dependency injection. The service uses the conversation ID to load and save graph state, then invokes `AskQuestionUseCase`.
5. **Retrieve and answer:** `VectorStoreDocumentRetriever` embeds the question and searches Chroma. Up to four matching passages go to `GeminiAnswerGenerator`, which answers from document context. The API returns answer, conversation ID, and citations for the frontend to render.

### Separate batch voice endpoint

`POST /api/v1/voice/ask` in `voice.py` is a separate batch workflow. It accepts a completed audio file; `AskVoiceQuestionUseCase.execute()` transcribes it with the Sarvam batch adapter, asks the question use case directly, and synthesizes the answer with Sarvam TTS. It returns transcript, answer, citations, and audio. The current frontend voice toggle instead uses realtime transcription followed by the normal question endpoint so the user can stop, review, and then send.
