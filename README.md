# Insurance CRM - Multi-Tenant SaaS Platform

A comprehensive multi-tenant CRM platform built specifically for Israeli insurance agencies. This system helps agents manage leads, analyze insurance contracts with AI, and get intelligent product recommendations.

## Features

### Core Capabilities
- **Multi-tenant architecture** with complete data isolation
- **Lead & Customer Management** - Full CRM with tasks and reminders
- **AI Contract Analysis** - OCR + Claude AI for structured data extraction
- **Smart Recommendations** - AI-powered product matching based on commissions and customer profiles
- **Vector Search** - Semantic search across contracts for citations and evidence
- **File Storage** - S3-compatible storage (MinIO locally, AWS S3 in production)
- **Role-Based Access Control** - Owner, Admin, Agent, and Back-office roles

### Tech Stack

**Backend:**
- FastAPI (Python 3.11+)
- PostgreSQL 16 with pgvector
- SQLAlchemy + Alembic
- Anthropic Claude 3.5 Sonnet
- Tesseract OCR
- MinIO/S3
- JWT authentication

**Frontend:**
- Next.js 14 (App Router)
- React 18
- TypeScript
- Tailwind CSS
- Axios

**Infrastructure:**
- Docker Compose for local development
- PostgreSQL with pgvector extension
- MinIO for S3-compatible storage

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Anthropic API key (for AI features)
- Optional: OpenAI API key (for embeddings)

### Setup

1. **Clone and navigate to the project:**
```bash
cd insure-crm
```

2. **Create environment file:**
```bash
cp .env.example .env
```

3. **Edit .env and add your API keys:**
```env
ANTHROPIC_API_KEY=your-anthropic-api-key-here
OPENAI_API_KEY=your-openai-api-key-here  # Optional
```

4. **Start the services:**
```bash
docker-compose up -d
```

This will start:
- PostgreSQL (port 5432)
- MinIO (port 9000, console on 9001)
- FastAPI backend (port 8000)
- Next.js frontend (port 3000)

5. **Run database migrations:**
```bash
docker-compose exec backend alembic upgrade head
```

6. **Access the application:**
- Frontend: http://localhost:3000
- Backend API docs: http://localhost:8000/docs
- MinIO console: http://localhost:9001 (admin/admin)

## Usage Guide

### 1. Sign Up

1. Visit http://localhost:3000/signup
2. Create your agency account with:
   - Agency name
   - Your full name
   - Email
   - Password (min 8 characters)

### 2. Manage Leads

**Create a lead:**
```bash
curl -X POST http://localhost:8000/leads \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    "phone": "050-1234567",
    "profile_data": {
      "age": 35,
      "needs": "life insurance",
      "property_value": 2000000
    }
  }'
```

**List leads:**
```bash
curl http://localhost:8000/leads \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 3. Upload & Analyze Contracts

**Upload a contract:**
```bash
curl -X POST http://localhost:8000/contracts \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@contract.pdf" \
  -F "insurance_company=Harel" \
  -F "product_type=Life Insurance" \
  -F "effective_date_start=2024-01-01"
```

**Trigger AI analysis:**
```bash
curl -X POST http://localhost:8000/contracts/{contract_id}/analyze \
  -H "Authorization: Bearer YOUR_TOKEN"
```

This will:
1. Run OCR to extract text
2. Use Claude to extract structured terms (commission rates, bonuses, eligibility)
3. Create vector embeddings for semantic search

**Get extracted terms:**
```bash
curl http://localhost:8000/contracts/{contract_id}/terms \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 4. Generate Recommendations

**Generate product recommendations for a lead:**
```bash
curl -X POST http://localhost:8000/leads/{lead_id}/recommendations \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Returns ranked products with:
- Score (0-100)
- Top reasons (commission rate, profile match, etc.)
- Evidence citations with page numbers

## API Documentation

### Authentication Endpoints

- `POST /auth/signup` - Create agency and owner user
- `POST /auth/login` - Login and get JWT token

### Lead Endpoints

- `POST /leads` - Create a lead
- `GET /leads` - List leads (with filters)
- `GET /leads/{id}` - Get lead details
- `PATCH /leads/{id}` - Update lead
- `DELETE /leads/{id}` - Delete lead
- `POST /leads/{id}/tasks` - Create task for lead
- `GET /leads/{id}/tasks` - List tasks

### Contract Endpoints

- `POST /contracts` - Upload contract file
- `GET /contracts` - List contracts (with filters)
- `GET /contracts/{id}` - Get contract details + download URL
- `POST /contracts/{id}/analyze` - Trigger AI analysis
- `GET /contracts/{id}/terms` - Get extracted terms
- `PATCH /contracts/{id}/terms` - Update terms (manual review)
- `POST /contracts/{id}/approve` - Mark as verified

### Recommendation Endpoints

- `POST /leads/{lead_id}/recommendations` - Generate recommendations
- `GET /leads/{lead_id}/recommendations` - Get recommendation history

## Database Schema

### Key Tables

**agencies** - Tenant root
- Multi-tenancy via `agency_id` foreign key on all tables

**users** - Authentication & RBAC
- Roles: owner, admin, agent, backoffice
- JWT tokens with agency_id claim

**leads** - CRM core
- Status workflow: new → contacted → quoted → won/lost
- JSONB profile_data for flexible customer attributes

**contracts** - Contract vault
- File storage in S3/MinIO
- Versioning support
- OCR raw_text storage

**contract_chunks** - Vector search
- pgvector embeddings (1536 dimensions)
- IVFFlat index for similarity search

**contract_terms** - AI-extracted data
- Structured JSONB with confidence scores
- Evidence quotes and page references

**recommendations** - Cached recommendations
- Ranked products with scores and explanations

**audit_logs** - Security & compliance
- All critical actions logged

## Architecture

### Multi-Tenancy

- **Row-Level Security**: All tables filtered by `agency_id`
- **JWT Claims**: Token contains `user_id` + `agency_id`
- **Tenant Context**: Dependency injection ensures isolation

### AI Pipeline

1. **OCR**: Tesseract extracts text (English + Hebrew support)
2. **Chunking**: Text split into ~1000 char chunks with overlap
3. **Embedding**: OpenAI text-embedding-3-small (1536D)
4. **Extraction**: Claude 3.5 Sonnet extracts structured terms
5. **Validation**: Confidence scores + manual review workflow

### Recommendation Engine

Scoring factors (weighted):
- Commission rate (30%)
- Bonus potential (20%)
- Lead profile match (30%)
- Payment terms (10%)
- Coverage details (10%)

## Development

### Backend Development

```bash
# Install dependencies
cd backend
pip install -r requirements.txt

# Run locally (without Docker)
uvicorn app.main:app --reload

# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Run tests
pytest
```

### Frontend Development

```bash
# Install dependencies
cd frontend
npm install

# Run dev server
npm run dev

# Build for production
npm run build
```

### Environment Variables

**Backend (.env):**
```env
DATABASE_URL=postgresql://user:pass@localhost:5432/insure_crm
JWT_SECRET_KEY=your-secret-key
ANTHROPIC_API_KEY=your-anthropic-key
OPENAI_API_KEY=your-openai-key
S3_ENDPOINT_URL=http://localhost:9000
S3_ACCESS_KEY=minioadmin
S3_SECRET_KEY=minioadmin
S3_BUCKET_NAME=insure-crm-files
CORS_ORIGINS=http://localhost:3000
```

**Frontend:**
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Project Structure

```
insure-crm/
├── backend/
│   ├── app/
│   │   ├── models/          # SQLAlchemy models
│   │   ├── schemas/         # Pydantic schemas
│   │   ├── routers/         # API endpoints
│   │   ├── services/        # Business logic
│   │   │   ├── ai_service.py        # Claude integration
│   │   │   ├── ocr_service.py       # Tesseract OCR
│   │   │   ├── vector_service.py    # pgvector
│   │   │   ├── recommendation_engine.py
│   │   │   └── storage_service.py   # MinIO/S3
│   │   ├── utils/           # Utilities
│   │   ├── alembic/         # Migrations
│   │   ├── main.py          # FastAPI app
│   │   ├── config.py        # Settings
│   │   ├── database.py      # DB setup
│   │   └── dependencies.py  # Auth dependencies
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/             # Next.js pages
│   │   ├── components/      # React components
│   │   └── lib/             # API client, auth
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## Security Features

- **JWT Authentication** with secure token handling
- **Password Hashing** using bcrypt
- **Input Validation** via Pydantic
- **SQL Injection Protection** via SQLAlchemy ORM
- **CORS Configuration** for API access control
- **File Type Validation** (max 50MB, PDF/PNG/JPEG only)
- **Audit Logging** for compliance
- **Tenant Isolation** at database level

## Troubleshooting

### Database connection error
```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# View logs
docker-compose logs postgres
```

### MinIO bucket not found
```bash
# Recreate bucket
docker-compose restart minio-init
```

### OCR not working (Hebrew text)
```bash
# Verify Tesseract Hebrew language pack
docker-compose exec backend tesseract --list-langs
# Should show: heb
```

### Frontend can't connect to backend
- Verify NEXT_PUBLIC_API_URL in frontend .env
- Check CORS_ORIGINS in backend .env
- Ensure backend is running: `curl http://localhost:8000/health`

## Production Deployment

### Backend

1. Use production database (not Docker)
2. Set strong JWT_SECRET_KEY
3. Use AWS S3 instead of MinIO
4. Enable HTTPS/TLS
5. Set DEBUG=false
6. Configure rate limiting
7. Set up monitoring (Sentry, etc.)

### Frontend

1. Build production bundle: `npm run build`
2. Deploy to Vercel/Netlify or self-host
3. Set production API URL
4. Enable CDN for static assets

### Database

1. Use managed PostgreSQL (AWS RDS, etc.)
2. Enable pgvector extension
3. Set up automated backups
4. Configure connection pooling

## Testing

The backend API can be tested via Swagger UI:
- Visit http://localhost:8000/docs
- Click "Authorize" and enter your JWT token
- Test all endpoints interactively

## Roadmap / Phase 2 Features

- [ ] Complete frontend UI (leads list, contract upload, recommendations panel)
- [ ] Real-time quote integration with insurance company APIs
- [ ] Comparison views (customer price vs agent commission)
- [ ] Email notifications and reminders
- [ ] Advanced analytics dashboard
- [ ] Mobile app
- [ ] Multi-language support (Hebrew UI)
- [ ] Export reports (PDF, Excel)
- [ ] Calendar integration
- [ ] WhatsApp integration for customer communication

## License

MIT License - See LICENSE file

## Support

For issues and questions:
- GitHub Issues: [Report a bug](https://github.com/yourrepo/issues)
- Email: support@example.com

---

Built with ❤️ for Israeli insurance agencies
