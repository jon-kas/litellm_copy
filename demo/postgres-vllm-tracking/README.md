# LiteLLM with PostgreSQL and vLLM - Usage Tracking Demo

This demo shows how to deploy LiteLLM proxy with PostgreSQL database for usage tracking, configured to work with locally hosted vLLM models.

## Features

- **PostgreSQL Database**: Persistent storage for usage tracking and analytics
- **LiteLLM Proxy**: Unified API interface for your vLLM models
- **Usage Tracking**: Automatic logging of all API calls, tokens, costs, and metadata
- **vLLM Integration**: Pre-configured for hosted vLLM endpoints

## Quick Start

### Prerequisites

- Docker and Docker Compose installed
- Access to a vLLM server (e.g., `http://trac-malenia.ern.nps.edu:8080/gpu1/v1`)

### 1. Start the Services

```bash
cd demo/postgres-vllm-tracking
docker-compose up -d
```

This will:
- Start PostgreSQL database on port 5432
- Start LiteLLM proxy on port 4000
- Automatically create database tables for usage tracking

### 2. Verify Services are Running

```bash
# Check container status
docker-compose ps

# Check LiteLLM health
curl http://localhost:4000/health

# View logs
docker-compose logs -f litellm
```

### 3. Test the API

```bash
# Make a completion request
curl -X POST http://localhost:4000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer sk-demo-key-12345" \
  -d '{
    "model": "gemma-3-27b-it",
    "messages": [
      {"role": "user", "content": "Hello! How are you?"}
    ]
  }'
```

## Configuration

### litellm_config.yaml

The configuration file defines:

- **model_list**: Your vLLM hosted models
  ```yaml
  model_list:
    - model_name: gemma-3-27b-it
      litellm_params:
        model: hosted_vllm/gemma-3-27b-it
        api_base: http://trac-malenia.ern.nps.edu:8080/gpu1/v1
  ```

- **master_key**: API authentication (change `sk-demo-key-12345` in production!)

### Adding More Models

Edit `litellm_config.yaml` and add more models to the `model_list`:

```yaml
model_list:
  - model_name: gemma-3-27b-it
    litellm_params:
      model: hosted_vllm/gemma-3-27b-it
      api_base: http://trac-malenia.ern.nps.edu:8080/gpu1/v1

  - model_name: your-other-model
    litellm_params:
      model: hosted_vllm/your-other-model
      api_base: http://your-server:8000/v1
```

Then restart:
```bash
docker-compose restart litellm
```

## Usage Tracking

### Viewing Usage Data

The PostgreSQL database automatically tracks:
- Request/response logs
- Token usage (prompt, completion, total)
- Model used
- Timestamps
- API keys used
- Costs (if configured)
- Errors and exceptions

### Query Usage Data

Connect to the database:

```bash
docker exec -it litellm_postgres psql -U llmproxy -d litellm
```

Example queries:

```sql
-- View recent requests
SELECT * FROM "LiteLLM_SpendLogs" ORDER BY "startTime" DESC LIMIT 10;

-- Total tokens used
SELECT
  model,
  COUNT(*) as requests,
  SUM("promptTokens") as prompt_tokens,
  SUM("completionTokens") as completion_tokens,
  SUM("totalTokens") as total_tokens
FROM "LiteLLM_SpendLogs"
GROUP BY model;

-- Usage by date
SELECT
  DATE("startTime") as date,
  COUNT(*) as requests,
  SUM("totalTokens") as tokens
FROM "LiteLLM_SpendLogs"
GROUP BY DATE("startTime")
ORDER BY date DESC;
```

### Access the UI Dashboard (Optional)

LiteLLM includes a web UI for viewing usage and managing API keys:

1. The UI is available at `http://localhost:4000/ui`
2. Use your master key to log in: `sk-demo-key-12345`

## Environment Variables

Key environment variables (set in `docker-compose.yml`):

- `DATABASE_URL`: PostgreSQL connection string for usage tracking
- `STORE_MODEL_IN_DB`: Enables storing model configs in database
- `LITELLM_MASTER_KEY`: Master API key (optional, set in config.yaml)
- `LITELLM_LOG`: Log level (INFO, DEBUG, ERROR)

## Production Considerations

### Security

1. **Change the master key**:
   - Edit `litellm_config.yaml` and set a strong master key
   - Or use environment variable: `LITELLM_MASTER_KEY=your-secure-key`

2. **Change database password**:
   - Update `POSTGRES_PASSWORD` in `docker-compose.yml`
   - Update `DATABASE_URL` to match

3. **Network security**:
   - Don't expose ports publicly without authentication
   - Use a reverse proxy (nginx, traefik) with SSL/TLS
   - Consider network isolation for vLLM servers

### Persistence

- PostgreSQL data is stored in a named volume `postgres_data`
- Data persists across container restarts
- Backup regularly: `docker exec litellm_postgres pg_dump -U llmproxy litellm > backup.sql`

### Performance

- Adjust database connection pooling if needed
- Monitor database size and set up log rotation
- Consider using Redis cache for frequently accessed data

## Troubleshooting

### LiteLLM can't connect to database

```bash
# Check if postgres is healthy
docker-compose ps

# Check logs
docker-compose logs postgres
docker-compose logs litellm
```

### Can't reach vLLM server

- Ensure the vLLM server URL is correct and accessible from Docker
- If vLLM is on `localhost`, use `host.docker.internal` (Mac/Windows) or host IP (Linux)
- Check firewall rules

### View detailed logs

```bash
# Follow logs
docker-compose logs -f

# Just LiteLLM logs
docker-compose logs -f litellm

# Enable debug mode
# Edit docker-compose.yml and change LITELLM_LOG to DEBUG
docker-compose restart litellm
```

## Stopping the Services

```bash
# Stop containers
docker-compose down

# Stop and remove data (WARNING: deletes all usage data)
docker-compose down -v
```

## API Reference

Once running, LiteLLM provides OpenAI-compatible endpoints:

- `POST /v1/chat/completions` - Chat completions
- `POST /v1/completions` - Text completions
- `GET /v1/models` - List available models
- `GET /health` - Health check
- `GET /metrics` - Prometheus metrics

Full API docs: http://localhost:4000/docs

## Learn More

- [LiteLLM Documentation](https://docs.litellm.ai/)
- [vLLM Documentation](https://docs.vllm.ai/)
- [LiteLLM Proxy Documentation](https://docs.litellm.ai/docs/simple_proxy)
- [Usage Tracking Guide](https://docs.litellm.ai/docs/proxy/usage_tracking)
