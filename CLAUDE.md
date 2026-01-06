# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Zerolan Live Robot** (零兰直播机器人) is an event-driven AI VTuber framework for live streaming. It integrates LLM dialogue, ASR/TTS, visual recognition, live platform connectivity (Bilibili/YouTube/Twitch), and Live2D avatar control.

**Version**: 2.1.4
**Python**: 3.10-3.11
**License**: MIT

## Essential Commands

```bash
# Environment setup
conda create --name ZerolanLiveRobot python=3.11
conda activate ZerolanLiveRobot
pip install -r requirements.txt

# Run main program (auto-generates config.yaml on first run)
python main.py

# Launch WebUI configuration interface (http://127.0.0.1:7860)
python webui.py

# Run tests
pytest tests/

# Run single test
pytest tests/test_event_emitter.py -v
```

## Architecture

### Event-Driven Core

The system is built around `TypedEventEmitter` (`event/event_emitter.py`):

```
Event Source → TypedEventEmitter → Listeners → Response
                    ↓
    Async: event loop | Sync: 4-worker thread pool
```

Key event types are registered in `event/registry.py`:
- `EventKeyRegistry.Device.MICROPHONE_VAD` - Voice detection
- `EventKeyRegistry.Pipeline.ASR/LLM/TTS` - AI pipeline outputs
- `EventKeyRegistry.LiveStream.DANMAKU` - Chat messages

### Layer Structure

```
bot.py (ZerolanLiveRobot)     ← Business logic, event handlers
         ↓
framework/                     ← BaseBot, Context, resource initialization
         ↓
pipeline/                      ← AI model HTTP clients (LLM, ASR, TTS, OCR, etc.)
         ↓
ZerolanCore (external)         ← AI inference service (port 11000+)
         ↓
devices/                       ← Hardware: Microphone (pyaudio+webrtcvad), Speaker (pygame)
```

### Key Modules

| Directory | Purpose |
|-----------|---------|
| `pipeline/` | AI model HTTP API clients (sync/async variants) |
| `services/` | External integrations: Live2D, Bilibili, OBS, Minecraft |
| `manager/` | Config, prompts, model management |
| `event/` | Event emitter, data structures, registry |
| `character/` | Bot personality config, text filters |
| `devices/` | Audio I/O, screen capture |

### Configuration System

- **File**: `resources/config.yaml` (auto-generated)
- **Models**: Pydantic classes in `config.py`
- **Hot reload**: Via WebUI (Gradio) or config manager

Config hierarchy:
```
ZerolanLiveRobotConfig
├── pipeline (LLM, ASR, TTS, OCR, VecDB)
├── service (live_stream, live2d, obs, game, browser)
├── character (bot_name, system_prompt, filters)
└── system (microphone defaults)
```

### Pipeline Pattern

All AI pipelines connect to ZerolanCore via HTTP:

```python
# Sync version
llm = LLMPipeline(LLMPipelineConfig(predict_url="http://127.0.0.1:11000/llm/predict"))
result = llm.predict(LLMQuery(text="Hello", history=[]))

# Async version
async_llm = LLMAsyncPipeline(config)
result = await async_llm.predict(query)
```

## Dependencies

### Internal
- **zerolan-data** (v1.5.0): Data structure definitions - install via SSH clone

### External Services Required
- **ZerolanCore**: AI inference server (LLM/ASR/TTS/OCR endpoints)
- Optional: Milvus (vector DB), OBS WebSocket

## Code Conventions

- **Type hints**: All public APIs use type annotations
- **Validation**: Pydantic models for config/data
- **Logging**: loguru for structured colorized logs
- **Concurrency**: asyncio + ThreadPoolExecutor(4 workers)
- **Decorators**: `@log_run_time()` for performance tracking

## Git Commit Style

Follow conventional commits:
- `docs:` Documentation
- `refactor:` Code restructuring
- `fix:` Bug fixes
- `feat:` New features
- `build:` Dependencies/version changes

## Extension Points

### Adding a New Pipeline
1. Create directory under `pipeline/`
2. Inherit `BaseSyncPipeline` or `BaseAsyncPipeline`
3. Define config in `config.py`
4. Initialize in `ZerolanLiveRobotContext`

### Adding Event Handlers
```python
@emitter.on(EventKeyRegistry.Pipeline.LLM)
async def handle_llm_response(event: LLMEvent):
    # Process LLM output
    pass
```

### Adding Live Platform Support
1. Create handler in `services/live_stream/`
2. Emit `LiveStreamDanmakuEvent` for incoming messages
