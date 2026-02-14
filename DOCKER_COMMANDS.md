# Docker Commands Reference

## Note on Docker Compose

Modern Docker Desktop uses `docker compose` (with a space) instead of `docker-compose` (with a hyphen).

The `start.sh` script automatically detects which version you have.

## Common Commands

### Starting Services

```bash
# Using the convenience script (recommended)
./start.sh

# Manual start
docker compose up -d

# Start and view logs
docker compose up
```

### Stopping Services

```bash
# Stop all services
docker compose down

# Stop and remove volumes (WARNING: deletes all data)
docker compose down -v
```

### Viewing Logs

```bash
# All services
docker compose logs

# Follow logs (real-time)
docker compose logs -f

# Specific service
docker compose logs backend
docker compose logs -f backend

# Last 100 lines
docker compose logs --tail=100 backend
```

### Rebuilding Services

```bash
# Rebuild backend after code changes
docker compose build backend

# Rebuild and restart
docker compose up -d --build backend

# Rebuild everything
docker compose build
docker compose up -d
```

### Executing Commands in Containers

```bash
# Run database migrations
docker compose exec backend alembic upgrade head

# Create a new migration
docker compose exec backend alembic revision --autogenerate -m "description"

# Open Python shell
docker compose exec backend python

# Open bash in backend container
docker compose exec backend bash

# Check Ollama connectivity from backend
docker compose exec backend curl http://host.docker.internal:11434/api/tags
```

### Database Operations

```bash
# Connect to PostgreSQL
docker compose exec postgres psql -U insure_user -d insure_crm

# Backup database
docker compose exec postgres pg_dump -U insure_user insure_crm > backup.sql

# Restore database
cat backup.sql | docker compose exec -T postgres psql -U insure_user insure_crm

# View database tables
docker compose exec postgres psql -U insure_user -d insure_crm -c "\dt"
```

### MinIO Operations

```bash
# Access MinIO console
open http://localhost:9001

# Or use mc CLI
docker compose exec minio-init mc ls myminio/insure-crm-files
```

### Service Status

```bash
# Check running services
docker compose ps

# Check resource usage
docker stats

# View service health
docker compose ps
```

### Troubleshooting

```bash
# Restart a specific service
docker compose restart backend

# Remove and recreate a service
docker compose rm -f backend
docker compose up -d backend

# View container details
docker compose exec backend env

# Check if backend can reach Ollama
docker compose exec backend ping host.docker.internal
docker compose exec backend curl http://host.docker.internal:11434/api/tags
```

### Development Workflow

```bash
# 1. Make code changes in backend/
# 2. Backend auto-reloads (--reload flag in docker-compose.yml)
# 3. If you change dependencies:
docker compose build backend
docker compose up -d backend

# For frontend changes:
# Frontend auto-reloads automatically
# If you change package.json:
docker compose build frontend
docker compose up -d frontend
```

### Clean Slate

```bash
# Stop everything and remove data
docker compose down -v

# Remove Docker images
docker compose down --rmi all

# Start fresh
./start.sh
```

### Useful Aliases

Add these to your `~/.zshrc` or `~/.bashrc`:

```bash
# Docker Compose shortcuts
alias dc='docker compose'
alias dcu='docker compose up -d'
alias dcd='docker compose down'
alias dcl='docker compose logs -f'
alias dcb='docker compose build'
alias dcr='docker compose restart'

# CRM specific
alias crm-start='cd ~/insure-crm && ./start.sh'
alias crm-stop='cd ~/insure-crm && docker compose down'
alias crm-logs='cd ~/insure-crm && docker compose logs -f backend'
alias crm-migrate='cd ~/insure-crm && docker compose exec backend alembic upgrade head'
```

## Quick Reference

| Task | Command |
|------|---------|
| Start all services | `./start.sh` or `docker compose up -d` |
| Stop all services | `docker compose down` |
| View logs | `docker compose logs -f` |
| Rebuild backend | `docker compose build backend && docker compose up -d backend` |
| Run migrations | `docker compose exec backend alembic upgrade head` |
| Access database | `docker compose exec postgres psql -U insure_user -d insure_crm` |
| Check Ollama from Docker | `docker compose exec backend curl http://host.docker.internal:11434/api/tags` |
| Backend shell | `docker compose exec backend bash` |
| Restart service | `docker compose restart backend` |
| Clean slate | `docker compose down -v && ./start.sh` |

## Troubleshooting Common Issues

### "No such service" error
```bash
# Check service names
docker compose ps

# Correct service names are: postgres, minio, backend, frontend
```

### Port already in use
```bash
# Find what's using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>

# Or change the port in docker-compose.yml
```

### Container won't start
```bash
# Check logs
docker compose logs backend

# Remove and recreate
docker compose rm -f backend
docker compose up -d backend
```

### Changes not reflected
```bash
# Rebuild the service
docker compose build backend
docker compose up -d backend

# Or restart
docker compose restart backend
```

### Database connection errors
```bash
# Check if Postgres is running
docker compose ps postgres

# Check Postgres logs
docker compose logs postgres

# Wait for healthy status
docker compose up -d
sleep 10
docker compose exec backend alembic upgrade head
```

---

For more help, see the main README.md or visit the Docker documentation.
