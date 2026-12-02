"""Provider adapters and model inference."""
import os
import re
from urllib.parse import urlparse
from openai import OpenAI
from google import genai
from google.genai import types

client = OpenAI(base_url='http://127.0.0.1:1234/v1', api_key=os.getenv('LM_STUDIO_API_KEY', 'lm-studio'), timeout=120, max_retries=0)
PROVIDERS = {'openai': ('https://api.openai.com/v1', 'OPENAI_API_KEY'), 'gemini': ('https://generativelanguage.googleapis.com/v1beta/openai/', 'GEMINI_API_KEY'), 'groq': ('https://api.groq.com/openai/v1', 'GROQ_API_KEY')}

def complete(model, messages, tokens=300):
    result = client.chat.completions.create(model=model, messages=messages, temperature=0, max_tokens=tokens)
    return (result.choices[0].message.content or '').strip()


def cloud_client(key, provider='openai'):
    if provider not in PROVIDERS:
        raise ValueError('Invalid cloud provider.')
    url, env = PROVIDERS[provider]
    key = key.strip() or os.getenv(env, '')
    if not key:
        raise ValueError(f'Enter a {provider} API key in settings.')
    if provider == 'gemini':
        return genai.Client(api_key=key)
    return OpenAI(api_key=key, base_url=url, timeout=120, max_retries=0)


def safe_error(e):
    code = getattr(e, 'status_code', None) or getattr(e, 'code', None)
    if code == 404 and hasattr(e, 'message'):
        detail = str(e.message)
        detail = re.sub('AIza[\\w-]+|sk-[\\w-]+', '[redacted]', detail)
        return 'Gemini model not found (404): ' + detail[:350]
    if code == 401:
        return 'Authentication failed (401): verify provider and API key.'
    if code == 403:
        return 'Access denied (403): check key permissions, region and model access.'
    if code == 429:
        return 'Quota or rate limit exceeded (429): check provider usage and billing.'
    if code == 404:
        return 'Model or endpoint not found (404): discover models and select another.'
    if code == 400:
        return 'Invalid request (400): model may not support this feature; try without web search.'
    if code:
        return f'Provider request failed (HTTP {code}).'
    if isinstance(e, ValueError):
        return str(e)
    return f'{type(e).__name__}: request or processing failed; check server connectivity.'


def gemini_answer(api, model, messages, web=False, tokens=1200):
    model = model.strip().removeprefix('models/')
    if not model:
        raise ValueError('Select a Gemini model first.')
    system = '\n'.join((m['content'] for m in messages if m['role'] == 'system'))
    contents = [types.Content(role='model' if m['role'] == 'assistant' else 'user', parts=[types.Part(text=m['content'])]) for m in messages if m['role'] != 'system']
    config = types.GenerateContentConfig(system_instruction=system or None, max_output_tokens=max(tokens, 1024))
    if web:
        config.tools = [types.Tool(google_search=types.GoogleSearch())]
    response = api.models.generate_content(model=model, contents=contents, config=config)
    answer = (response.text or '').strip()
    if not answer:
        raise ValueError('Gemini returned no text; try a larger output budget or another model.')
    sources = []
    for candidate in response.candidates or []:
        metadata = candidate.grounding_metadata
        for chunk in metadata.grounding_chunks or [] if metadata else []:
            w = chunk.web
            if w and w.uri and (urlparse(w.uri).scheme in ('http', 'https')):
                entry = {'url': w.uri, 'title': w.title or w.uri}
                if entry not in sources:
                    sources.append(entry)
    if web and (not sources):
        answer = 'No verifiable search sources were returned. ' + answer
    return (answer, sources)


def provider_answer(api, provider, key, model, messages, web=False, tokens=1200):
    if provider == 'openai':
        return cloud_answer(api, model, messages, web, tokens)
    if provider == 'gemini':
        return gemini_answer(api, model, messages, web, tokens)
    if web:
        raise ValueError('Web search is supported for Gemini and OpenAI only.')
    result = api.chat.completions.create(model=model.removeprefix('models/'), messages=messages, max_tokens=max(tokens, 1024))
    return ((result.choices[0].message.content or '').strip(), [])


def cloud_answer(api, model, messages, web=False, tokens=1200):
    kwargs = dict(model=model, input=messages, max_output_tokens=tokens, store=False)
    if web:
        kwargs.update(tools=[{'type': 'web_search'}], tool_choice='required')
    result = api.responses.create(**kwargs)
    sources = []
    for item in result.output:
        for content in getattr(item, 'content', []) or []:
            for ann in getattr(content, 'annotations', []) or []:
                if getattr(ann, 'type', None) == 'url_citation' and urlparse(ann.url).scheme in ('https', 'http'):
                    entry = {'title': ann.title, 'url': ann.url}
                    if entry not in sources:
                        sources.append(entry)
    return (result.output_text.strip(), sources)
