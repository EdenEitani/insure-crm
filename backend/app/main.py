from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings

# Import routers
from .routers import auth, leads, contracts, contract_analysis, recommendations

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "app": settings.app_name,
        "docs": "/docs"
    }


@app.get("/health")
async def health():
    """Health check for monitoring"""
    return {"status": "healthy"}


# Register routers
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(leads.router, prefix="/leads", tags=["leads"])
app.include_router(contracts.router, prefix="/contracts", tags=["contracts"])
app.include_router(contract_analysis.router, prefix="/contracts", tags=["contract-analysis"])
app.include_router(recommendations.router, prefix="", tags=["recommendations"])
# app.include_router(agencies.router, prefix="/agencies", tags=["agencies"])
