# Triad AI Coach v1.0

A local, voice-enabled learning prototype with three specialist coaches: Business Strategy, AI Technical Knowledge and Cloud Technical Knowledge. It explores multi-provider LLM inference, intent-based coach handovers and hands-free interaction.

## Development approach

Triad AI Coach is a personal learning and experimentation project, built to understand how large language models (LLMs) work in practice and how they can be integrated into a functioning AI application. The objective is to gain hands-on experience rather than develop an operational or enterprise-grade product.

The project explores:

- Running local LLMs through LM Studio and understanding their hardware requirements and limitations.
- Connecting applications to cloud LLMs through APIs, including authentication, model discovery and inference.
- Comparing local and cloud inference in terms of response quality, resource constraints, privacy and cost considerations.
- Experimenting with system prompts, intent-based coach routing, voice processing and live web grounding.
- Troubleshooting integration issues and understanding how individual AI components work together.

The application was developed iteratively using AI-assisted coding, hands-on testing and troubleshooting. The emphasis is on learning by building, experimenting with different approaches and understanding the underlying technical decisions.

### Development environment

- **Device:** MacBook Air (Apple M5)
- **Memory:** 24 GB unified memory
- **Storage:** 512 GB SSD
- **Operating system:** macOS
- **Local inference:** LM Studio
- **Cloud inference tested:** Google Gemini API

The local hardware constraints motivated experimentation with cloud-based inference as an alternative to smaller on-device models. macOS is the functionally tested platform for v1.0; Windows and Linux have not been validated, and speech synthesis currently depends on macOS-native utilities.

This release is an experimental prototype intended for personal learning, not a production deployment.

## Quick start (recommended: Gemini)

You can try the app without installing a local LLM. A Google account and a Gemini API key are required for this option.

1. Visit [Google AI Studio — API keys](https://aistudio.google.com/apikey), sign in and create an API key. Select or create a Google Cloud project if prompted.
2. Copy the key privately. Selected models have free-tier access subject to eligibility, quota and regional availability; search grounding may have separate charges. See [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing).
3. Clone or download this repository, then run the following from its root on macOS (Python 3.11 or 3.12 recommended).

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

4. Open [http://127.0.0.1:8501](http://127.0.0.1:8501) in Chrome. Select **Cloud AI → Google Gemini**, paste your key in the password field, click **Discover models**, and select an available text-generation Flash model. Click **Test API connection**. Leave web search and local fallback disabled for the first test.
5. Try typing “How are you today?” and then ask an AI or cloud question while the Business coach is selected. Select **Start conversation**, grant microphone permission, and speak. Whisper downloads its speech recognition model on first voice use.

If LM Studio is not running, its initial connection warning can be ignored in Cloud AI mode. No ChatGPT subscription is required for Gemini. Never commit an API key or include it in screenshots.

## Other inference options

- **Local:** Start LM Studio's local server at `http://127.0.0.1:1234/v1`, load a chat model and refresh local models.
- **Cloud:** Gemini (native SDK), OpenAI or Groq (OpenAI-compatible clients). Supply your own provider key and select a supported model.
- **Hybrid:** A simple heuristic chooses local or cloud inference based on the request. Optional local fallback is restricted to non-current, non-search requests.
- **Web search:** Optional Google Search grounding or OpenAI web search for supported models. Sources are displayed when returned; no search support for Groq in this implementation.

## Architecture

```mermaid
flowchart TD
    A[Browser voice or text] --> B[Flask API]
    B --> C[Whisper transcription if audio]
    C --> D[Coach routing]
    D --> E[Provider adapter]
    E --> F[LM Studio or cloud model]
    F --> G[macOS speech synthesis]
    G --> A
```

`app.py` handles HTTP requests and conversation orchestration; `routing.py` defines domains and intent classification; `providers.py` handles inference; `audio.py` handles local transcription and speech synthesis. Browser assets are in `templates/` and `static/`.

## Testing

```bash
python -m unittest discover -s tests -v
```

These tests use stubbed inference and validate routing control flow, not model classification accuracy. For live testing, see [manual acceptance checks](docs/testing.md).

## Design decisions and limitations

- Native Gemini SDK was selected after model discovery succeeded but the compatibility endpoint returned 404 in the original prototype.
- Half-duplex voice interaction pauses input during playback to reduce feedback; interruptions are not supported.
- Router outputs are probabilistic. Invalid outputs default to the current coach.
- Voice output requires macOS `say` and `afconvert`; English transcription only. Browser voice capture uses a deprecated ScriptProcessor API.
- Conversation history and API keys are held in browser page memory. Cloud requests send transcripts and relevant conversation history to the selected provider. The app binds to loopback and is not designed for public hosting.
- This is a personal learning prototype, not a production service. No measured performance or accuracy claims are made.

