# Manual acceptance checks

Run on macOS with an actual provider key or LM Studio model. Record the date, model, result and any errors; do not publish credentials.

| Test | Expected result |
|---|---|
| Greeting | Current coach responds naturally |
| Ask business strategy from AI coach | Business coach takes over |
| Ask RAG from Business coach | AI coach takes over |
| Ask Kubernetes networking from AI coach | Cloud coach takes over |
| Ask unrelated cooking question | Coach declines substantive request |
| Start voice conversation | Speech auto-submits after silence; response plays; listening resumes |
| Invalid key | Sanitised error shown |
| Search enabled, current news | Sources displayed if returned |
| Local fallback enabled, eligible cloud failure | Local response with warning |

These are expected outcomes, not a record of completed tests.
