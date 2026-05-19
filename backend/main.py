from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import sentiment

app = FastAPI(
    title="AWS Comprehend Sentiment Analyzer API",
    description="Analyze text sentiment using Amazon Comprehend",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(sentiment.router, prefix="/api/v1", tags=["Sentiment"])


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "ok", "service": "sentiment-analyzer-backend"}


@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "AWS Comprehend Sentiment Analyzer API",
        "docs": "/docs",
        "health": "/health",
    }
