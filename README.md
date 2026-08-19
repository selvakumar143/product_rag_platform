# E-commerce Product RAG Platform

Flask + SQLAlchemy + JWT admin + API tokens + domain whitelist + OpenSearch BM25/kNN + RRF + Sentence Transformers + local Ollama + React admin/search tester.

## Run

```bash
docker compose up -d
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python seed.py
python run.py
```

For local LLM:
```bash
docker exec -it product-rag-platform-ollama-1 ollama pull llama3.2:3b
```
Container name can differ; `docker compose exec ollama ollama pull llama3.2:3b` is safer.

Frontend:
```bash
cd frontend
npm install
npm run dev
```

Admin: `admin@example.com` / `Admin@12345` (local seed only; change immediately).

## APIs

Admin JWT:
`POST /api/auth/login`

Product ingestion:
`POST /api/products/ingest` with `X-API-Token` and allowed `Origin`.

Search:
`GET /api/search?q=comfortable%20travel%20pants&top_k=5`

Summary:
`GET /api/products/{id}/summary`

## Production notes

Use PostgreSQL, HTTPS, OpenSearch TLS/auth, secret manager, rate limiting, audit logs, background ingestion, exact CORS/origin allowlists, token rotation, request validation and monitoring. Do not expose admin endpoints publicly. API-token/domain checks are defense-in-depth; never treat Origin as authentication.


# E-commerce Product RAG Platform v2

Provider-agnostic e-commerce RAG platform.

## LLM providers

Supported adapters:

- Ollama / local
- OpenAI
- Anthropic / Claude
- Google Gemini
- AWS Bedrock (Claude Messages API adapter)

The application uses one interface:

```python
provider = get_llm_provider()
answer = provider.generate(prompt)
```

The RAG/search code does not need to know which provider is active.

## Admin configuration

React admin supports:

- Provider selection
- Model selection
- API key
- Base URL
- Temperature
- Max tokens
- Test connection
- Save configuration

Secrets are stored server-side. The API key is never sent to the storefront.

## Example configurations

### Ollama

```text
Provider: ollama
Model: llama3.2:3b
Base URL: http://localhost:11434
API key: empty
```

### OpenAI

```text
Provider: openai
Model: gpt-4.1-mini
API key: sk-...
```

### Claude

```text
Provider: anthropic
Model: claude-3-5-haiku-latest
API key: sk-ant-...
```

### Gemini

```text
Provider: gemini
Model: gemini-2.0-flash
API key: ...
```

### AWS Bedrock

```text
Provider: bedrock
Model: an Anthropic Claude Bedrock model ID
AWS credentials: IAM role/environment
AWS_REGION: us-east-1
```

## Important embedding rule

LLM provider changes do NOT require rebuilding embeddings.

Changing the embedding model usually DOES require re-embedding and rebuilding/reindexing vectors because vector dimensions/representation change.

## Run

```bash
docker compose up -d

# If using Ollama container:
docker exec -it product-rag-ollama ollama pull llama3.2:3b

cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python seed.py
python run.py

# In another terminal:
cd frontend
npm install
npm run dev
```

Admin:

```text
http://localhost:5173
```

Seeded development account:

```text
admin@example.com
Admin@12345
```

Change it immediately outside local development.

## API security

Public/storefront APIs use:

```text
X-API-Token
+
Origin/Referer domain whitelist
```

Admin APIs use:

```text
JWT
+
admin role
```

Raw API tokens are never stored; only SHA-256 hashes are stored.

## Production hardening

Before production:

- PostgreSQL instead of SQLite
- TLS for Flask/OpenSearch
- Secrets Manager/Vault
- OpenSearch authentication
- Redis rate limiting/cache
- background ingestion using Celery/SQS
- strict CORS
- exact origin allowlist
- token rotation/revocation
- audit logs
- request validation
- reranker
- RAG evaluation
- observability
- never expose LLM API keys to React
- disable the bootstrap endpoint
- configure vector filters according to your exact OpenSearch version

Domain whitelisting is defense-in-depth, not a replacement for API authentication.
