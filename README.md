# Triad AI Coach v1.0

A local, voice-enabled learning prototype with three specialist coaches: Business Strategy, AI Technical Knowledge and Cloud Technical Knowledge. It explores multi-provider LLM inference, intent-based coach handovers and hands-free interaction.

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

## Development approach

The application was developed and functionally tested on a MacBook Air with an Apple M5 chip, 24 GB of unified memory and a 512 GB SSD, running macOS. This hardware was used to explore local LLM inference through LM Studio alongside cloud inference through the Gemini API, balancing model capability with local resource constraints.

macOS is the validated development platform for v1.0. Windows and Linux have not been functionally tested, and the current speech synthesis implementation depends on macOS-native utilities.

Developed iteratively using AI-assisted implementation, user-defined requirements, integration testing and troubleshooting. The v1.0 release separates application responsibilities and adds reproducible setup instructions and basic routing tests.
