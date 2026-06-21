from fastapi import FastAPI
from server.api import routes, search, cards, agentos_integration

app = FastAPI(
    title="TruthLayer API",
    description="AgentOS Fact-Checking Intelligence Engine",
    version="1.0.0"
)

app.include_router(routes.router, prefix="/api/v1/truth")
app.include_router(search.router, prefix="/api/v1/truth")
app.include_router(cards.router, prefix="/api/v1/truth")
app.include_router(agentos_integration.router, prefix="/api/v1/internal/truth")

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "TruthLayer"}
