# Using Local Ollama Instead of Anthropic API

This project has been configured to use **Ollama** (local LLM) instead of the Anthropic Claude API. This means:

✅ **No API costs** - Everything runs locally
✅ **Complete privacy** - Your contract data never leaves your Mac
✅ **No API rate limits** - Process as many contracts as you want
⚠️ **Slower processing** - Local models are slower than cloud APIs
⚠️ **Quality may vary** - Results depend on which Ollama model you use

## Prerequisites

1. **Mac with sufficient resources**
   - Minimum: 8GB RAM for 7B models (llama3.1)
   - Recommended: 16GB+ RAM for better models
   - Storage: ~4-8GB per model

2. **Ollama installed**
   - Download from: https://ollama.ai
   - Or install via Homebrew: `brew install ollama`

## Setup Steps

### 1. Install and Start Ollama

```bash
# Install Ollama (if not already installed)
brew install ollama

# Start Ollama service
ollama serve
```

Leave this terminal running. Ollama will be available at `http://localhost:11434`

### 2. Pull a Model

In a new terminal, pull a model. Recommended models:

**Option A: Llama 3.1 (8B) - Balanced** ⭐ Recommended
```bash
ollama pull llama3.1
```

**Option B: Mistral (7B) - Faster but less accurate**
```bash
ollama pull mistral
```

**Option C: Llama 3.1 (70B) - Best quality but slow** (Requires 32GB+ RAM)
```bash
ollama pull llama3.1:70b
```

**Option D: Qwen 2.5 (7B) - Good for structured output**
```bash
ollama pull qwen2.5
```

### 3. Verify Ollama is Running

```bash
# Test the API
curl http://localhost:11434/api/tags

# Should return a list of installed models
```

### 4. Configure the Application

The `.env` file is already configured to use Ollama:

```env
# AI Services - Using Local Ollama
OLLAMA_URL=http://host.docker.internal:11434
OLLAMA_MODEL=llama3.1  # Change this to your preferred model
```

**Important**:
- `host.docker.internal` is used because the backend runs in Docker
- This special DNS name allows Docker containers to access the Mac host
- If running backend locally (not in Docker), use `http://localhost:11434`

### 5. Update Model in .env (Optional)

If you want to use a different model, edit `.env`:

```env
# For Mistral
OLLAMA_MODEL=mistral

# For Qwen
OLLAMA_MODEL=qwen2.5

# For Llama 3.1 70B
OLLAMA_MODEL=llama3.1:70b
```

## Usage

Start the application normally:

```bash
./start.sh
```

The AI contract analysis will now use your local Ollama model instead of Anthropic's API.

## Testing Ollama Integration

1. **Test Ollama directly**:
```bash
curl http://localhost:11434/api/generate -d '{
  "model": "llama3.1",
  "prompt": "Extract commission rate from: Commission is 8% of premium",
  "stream": false
}'
```

2. **Upload a contract via the API**:
```bash
# First, get a JWT token by signing up/logging in
# Then upload a contract
curl -X POST http://localhost:8000/contracts \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@contract.pdf" \
  -F "insurance_company=Test" \
  -F "product_type=Life"

# Trigger analysis
curl -X POST http://localhost:8000/contracts/{contract_id}/analyze \
  -H "Authorization: Bearer YOUR_TOKEN"
```

3. **Monitor Ollama logs**:
```bash
# In the Ollama terminal, you'll see requests being processed
```

## Performance Expectations

### Llama 3.1 8B (Recommended)
- **Speed**: ~5-10 tokens/second (M1/M2 Mac)
- **Quality**: Good for structured extraction
- **Contract analysis time**: 1-3 minutes per document
- **RAM usage**: 6-8GB

### Mistral 7B (Faster)
- **Speed**: ~10-15 tokens/second
- **Quality**: Decent, may miss some details
- **Contract analysis time**: 30-90 seconds per document
- **RAM usage**: 5-7GB

### Qwen 2.5 7B (Best for JSON)
- **Speed**: ~8-12 tokens/second
- **Quality**: Excellent for structured output
- **Contract analysis time**: 1-2 minutes per document
- **RAM usage**: 6-8GB

## Troubleshooting

### Issue: "Connection refused" when analyzing contracts

**Solution**: Make sure Ollama is running
```bash
ollama serve
```

### Issue: "Model not found"

**Solution**: Pull the model first
```bash
ollama pull llama3.1
```

### Issue: Very slow processing

**Causes**:
- Model is too large for your RAM
- Mac is thermal throttling

**Solutions**:
- Use a smaller model (7B instead of 70B)
- Close other applications
- Ensure adequate cooling

### Issue: Docker can't connect to host Ollama

**Solution**: Verify `host.docker.internal` works
```bash
# From inside the backend container
docker-compose exec backend ping host.docker.internal

# If it fails, you may need to add to docker-compose.yml:
# extra_hosts:
#   - "host.docker.internal:host-gateway"
```

Already added to docker-compose.yml:
```yaml
backend:
  extra_hosts:
    - "host.docker.internal:host-gateway"
```

### Issue: Poor quality extractions

**Solutions**:
1. Use a better model (qwen2.5 or llama3.1:70b)
2. Improve the OCR quality (better scans)
3. Manually review and correct extracted terms

## Comparison: Ollama vs Anthropic

| Feature | Ollama (Local) | Anthropic Claude |
|---------|---------------|------------------|
| **Cost** | Free | ~$3-15 per 1M tokens |
| **Privacy** | 100% private | Data sent to Anthropic |
| **Speed** | Slower (1-3 min) | Fast (~10 seconds) |
| **Quality** | Good | Excellent |
| **Setup** | Requires powerful Mac | API key only |
| **Limits** | Your hardware | API rate limits |
| **Hebrew** | Depends on model | Excellent |

## Recommended Model by Use Case

**For Testing/Development**:
- `mistral` - Fast and good enough

**For Production with Quality**:
- `qwen2.5` or `llama3.1` - Best balance

**For Maximum Quality** (if you have 32GB+ RAM):
- `llama3.1:70b` - Close to Claude quality

**For Hebrew Documents**:
- `llama3.1` - Better multilingual support

## Switching Back to Anthropic

If you want to use Anthropic instead:

1. Edit `backend/app/services/ai_service.py`:
   - Uncomment the original Anthropic code
   - Comment out the Ollama code

2. Edit `backend/requirements.txt`:
   - Uncomment `anthropic==0.39.0`

3. Edit `.env`:
   - Add your `ANTHROPIC_API_KEY`

4. Rebuild Docker:
```bash
docker-compose down
docker-compose build backend
docker-compose up -d
```

## Additional Resources

- Ollama documentation: https://github.com/ollama/ollama
- Model library: https://ollama.ai/library
- Ollama API docs: https://github.com/ollama/ollama/blob/main/docs/api.md
- Discord community: https://discord.gg/ollama

## Tips for Best Results

1. **Use good quality scans** - Better OCR = better AI extraction
2. **Review extractions** - Always verify AI output
3. **Experiment with models** - Different models work better for different contracts
4. **Monitor RAM usage** - Don't run models too large for your Mac
5. **Be patient** - Local LLMs are slower but free!

---

Enjoy running AI completely locally on your Mac! 🚀
