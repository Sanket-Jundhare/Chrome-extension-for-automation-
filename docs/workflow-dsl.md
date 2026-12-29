# OneClick Workflow Definition (OWD) v1

A workflow has:
- `schema_version`
- `workflow.name`
- `workflow.steps[]`

Supported MVP step types:
- `navigate`: `{ "type": "navigate", "url": "https://example.com" }`
- `click`: `{ "type": "click", "target": { "role": "button|link", "name": "Exact accessible name" } }`

Future step types:
- `fill` with variable/credential references
- `select`
- `wait_for`
- `extract`
- `assert`
- `snapshot`
- `compare`
- `notify`
- `approval`

Never put passwords, session cookies, OTPs, API keys, or other secrets in a workflow definition.
