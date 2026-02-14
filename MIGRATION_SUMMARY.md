# Migration from Anthropic to Local Ollama

## Changes Made

The application has been successfully migrated from using Anthropic's Claude API to a **local Ollama** instance running on your Mac. This provides:

- ✅ **Zero API costs** - All AI processing is local
- ✅ **100% privacy** - Contract data never leaves your computer
- ✅ **No rate limits** - Process unlimited contracts
- ✅ **No internet dependency** - Works completely offline

## Files Modified

### 1. **backend/app/services/ai_service.py**
- **Before**: Used Anthropic Python SDK
- **After**: Uses HTTP requests to Ollama API at `http://localhost:11434`
- **API Call**: Changed from `client.messages.create()` to `requests.post()`

### 2. **backend/app/config.py**
- Added `ollama_url` and `ollama_model` settings
- Made `anthropic_api_key` optional (was required)
- Default Ollama URL: `http://host.docker.internal:11434` (for Docker → Mac host)

### 3. **backend/requirements.txt**
- Removed `anthropic==0.39.0` (commented out as optional)
- Added `requests==2.31.0` (for Ollama API calls)

### 4. **.env and .env.example**
- Added Ollama configuration:
  ```env
  OLLAMA_URL=http://host.docker.internal:11434
  OLLAMA_MODEL=llama3.1
  ```
- Made Anthropic key optional

### 5. **docker-compose.yml**
- Added `extra_hosts` to backend service:
  ```yaml
  extra_hosts:
    - "host.docker.internal:host-gateway"
  ```
  This allows Docker containers to access services on the Mac host

- Added Ollama environment variables to backend service

### 6. **start.sh**
- Removed Anthropic API key check
- Added Ollama availability check
- Shows available Ollama models on startup

### 7. **New Files**
- **OLLAMA_SETUP.md** - Complete guide for setting up Ollama
- **MIGRATION_SUMMARY.md** - This file

## How It Works

```
┌─────────────────────────────────────────────────────┐
│ Mac (Host Machine)                                   │
│                                                      │
│  ┌──────────────┐                                   │
│  │ Ollama       │ :11434                            │
│  │ llama3.1     │                                   │
│  └──────▲───────┘                                   │
│         │                                            │
│         │ HTTP API calls                             │
│         │                                            │
│  ┌──────┴───────────────────────────┐               │
│  │ Docker Container                 │               │
│  │                                  │               │
│  │  ┌────────────────────────────┐ │               │
│  │  │ FastAPI Backend            │ │               │
│  │  │                            │ │               │
│  │  │ ai_service.py              │ │               │
│  │  │   ↓                        │ │               │
│  │  │ POST /api/generate         │ │               │
│  │  │ to host.docker.internal    │ │               │
│  │  └────────────────────────────┘ │               │
│  └──────────────────────────────────┘               │
└─────────────────────────────────────────────────────┘
```

## API Endpoint Comparison

### Anthropic API (Before)
```python
response = self.client.messages.create(
    model="claude-3-5-sonnet-20241022",
    max_tokens=4096,
    messages=[{"role": "user", "content": prompt}]
)
response_text = response.content[0].text
```

### Ollama API (After)
```python
response = requests.post(
    f"{self.ollama_url}/api/generate",
    json={
        "model": self.model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1,
            "num_predict": 4096
        }
    }
)
response_text = response.json()["response"]
```

## Setup Instructions

### Quick Start

1. **Install Ollama**:
   ```bash
   brew install ollama
   ```

2. **Start Ollama** (in a separate terminal):
   ```bash
   ollama serve
   ```

3. **Pull a model**:
   ```bash
   ollama pull llama3.1
   ```

4. **Start the CRM**:
   ```bash
   ./start.sh
   ```

See **OLLAMA_SETUP.md** for detailed instructions, model recommendations, and troubleshooting.

## Testing the Integration

1. **Verify Ollama is accessible from Docker**:
   ```bash
   # Start the services
   ./start.sh

   # Test from inside the container
   docker-compose exec backend curl http://host.docker.internal:11434/api/tags
   ```

2. **Upload and analyze a contract**:
   - Visit http://localhost:8000/docs
   - Sign up / Login
   - Upload a contract via POST /contracts
   - Trigger analysis via POST /contracts/{id}/analyze
   - Wait 1-3 minutes (local models are slower)
   - Check results via GET /contracts/{id}/terms

3. **Monitor Ollama processing**:
   ```bash
   # In the Ollama terminal, you'll see:
   # [model] processing request...
   # [model] generated response
   ```

## Performance Comparison

| Metric | Anthropic Claude | Ollama llama3.1 |
|--------|------------------|------------------|
| **Speed** | ~10 seconds | ~1-3 minutes |
| **Quality** | Excellent | Good |
| **Cost** | $3-15 per 1M tokens | Free |
| **Privacy** | Cloud | Local |
| **Setup** | API key | Install + Model |
| **RAM** | N/A | 6-8 GB |

## Model Recommendations

For this insurance CRM use case:

1. **Best for Production**: `qwen2.5` or `llama3.1`
   - Good structured JSON output
   - Reasonable speed
   - High accuracy

2. **Best for Testing**: `mistral`
   - Fast
   - Lower RAM usage
   - Decent accuracy

3. **Best Quality** (if you have 32GB+ RAM): `llama3.1:70b`
   - Close to Claude quality
   - Much slower
   - Requires significant RAM

## Switching Back to Anthropic

If you need to switch back to Anthropic:

1. Edit `backend/requirements.txt`:
   ```
   # Uncomment this line:
   anthropic==0.39.0
   ```

2. Edit `backend/app/services/ai_service.py`:
   - Restore original Anthropic code (see git history)

3. Edit `.env`:
   ```env
   ANTHROPIC_API_KEY=sk-ant-your-key-here
   ```

4. Rebuild:
   ```bash
   docker-compose down
   docker-compose build backend
   docker-compose up -d
   ```

## Troubleshooting

### "Connection refused" error
- **Cause**: Ollama not running
- **Fix**: Run `ollama serve` in a separate terminal

### "Model not found" error
- **Cause**: Model not downloaded
- **Fix**: Run `ollama pull llama3.1`

### Very slow processing
- **Cause**: Model too large for your RAM
- **Fix**: Use smaller model or add more RAM

### Docker can't reach Ollama
- **Cause**: `host.docker.internal` not working
- **Fix**: Already configured in docker-compose.yml with `extra_hosts`

## Benefits Summary

**Cost Savings**:
- Analyzing 100 contracts with Claude: ~$10-50
- Analyzing 100 contracts with Ollama: $0

**Privacy**:
- All sensitive insurance contract data stays on your Mac
- No data sent to third-party APIs
- Compliant with data protection regulations

**Flexibility**:
- Switch models instantly (llama, mistral, qwen)
- Customize model parameters
- No rate limits or quotas

**Trade-offs**:
- Slower processing time
- Requires good hardware (Mac M1/M2 recommended)
- Quality depends on model choice

---

**Ready to use!** Your CRM now runs completely locally with zero API costs. 🎉
