from pydantic import BaseModel, Field
from typing import List, Optional


class TextInput(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000, description="Text to analyze")
    language_code: str = Field(default="en", description="ISO 639-1 language code")


class SentimentScores(BaseModel):
    positive: float = Field(..., alias="Positive")
    negative: float = Field(..., alias="Negative")
    neutral: float = Field(..., alias="Neutral")
    mixed: float = Field(..., alias="Mixed")

    model_config = {"populate_by_name": True}


class SentimentResponse(BaseModel):
    text: str
    sentiment: str
    scores: SentimentScores
    dominant_score: float
    language_code: str


class BatchTextInput(BaseModel):
    texts: List[str] = Field(..., min_length=1, max_items=25, description="List of texts (max 25)")
    language_code: str = Field(default="en", description="ISO 639-1 language code")


class BatchItemResult(BaseModel):
    index: int
    text: str
    sentiment: Optional[str] = None
    scores: Optional[SentimentScores] = None
    dominant_score: Optional[float] = None
    error: Optional[str] = None


class BatchSentimentResponse(BaseModel):
    total: int
    successful: int
    failed: int
    results: List[BatchItemResult]
