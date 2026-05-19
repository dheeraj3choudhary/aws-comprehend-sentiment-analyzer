from fastapi import APIRouter, UploadFile, File, HTTPException
from models.schemas import (
    TextInput,
    SentimentResponse,
    SentimentScores,
    BatchTextInput,
    BatchSentimentResponse,
    BatchItemResult,
)
from services.comprehend import analyze_sentiment, batch_analyze_sentiment, get_dominant_score
import pandas as pd
import io

router = APIRouter()


@router.post("/analyze", response_model=SentimentResponse)
async def analyze_single(payload: TextInput):
    """Analyze sentiment of a single text using Amazon Comprehend."""
    result = analyze_sentiment(payload.text, payload.language_code)

    scores = result["SentimentScore"]
    dominant = get_dominant_score(scores)

    return SentimentResponse(
        text=payload.text,
        sentiment=result["Sentiment"],
        scores=SentimentScores(**scores),
        dominant_score=round(dominant, 4),
        language_code=payload.language_code,
    )


@router.post("/batch-analyze", response_model=BatchSentimentResponse)
async def analyze_batch(payload: BatchTextInput):
    """Analyze sentiment for a batch of texts (max 25)."""
    if len(payload.texts) > 25:
        raise HTTPException(status_code=400, detail="Maximum 25 texts allowed per batch request.")

    result = batch_analyze_sentiment(payload.texts, payload.language_code)

    items: list[BatchItemResult] = []

    # Successful results
    for item in result.get("ResultList", []):
        idx = item["Index"]
        scores = item["SentimentScore"]
        items.append(
            BatchItemResult(
                index=idx,
                text=payload.texts[idx],
                sentiment=item["Sentiment"],
                scores=SentimentScores(**scores),
                dominant_score=round(get_dominant_score(scores), 4),
            )
        )

    # Error results
    for err in result.get("ErrorList", []):
        idx = err["Index"]
        items.append(
            BatchItemResult(
                index=idx,
                text=payload.texts[idx],
                error=f"{err['ErrorCode']}: {err['ErrorMessage']}",
            )
        )

    items.sort(key=lambda x: x.index)

    return BatchSentimentResponse(
        total=len(payload.texts),
        successful=len(result.get("ResultList", [])),
        failed=len(result.get("ErrorList", [])),
        results=items,
    )


@router.post("/analyze-csv", response_model=BatchSentimentResponse)
async def analyze_csv(file: UploadFile = File(...), language_code: str = "en"):
    """
    Upload a CSV file with a 'text' column.
    Returns batch sentiment analysis for up to 25 rows.
    """
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported.")

    contents = await file.read()
    try:
        df = pd.read_csv(io.StringIO(contents.decode("utf-8")))
    except Exception:
        raise HTTPException(status_code=400, detail="Could not parse CSV file.")

    if "text" not in df.columns:
        raise HTTPException(status_code=400, detail="CSV must contain a 'text' column.")

    texts = df["text"].dropna().astype(str).tolist()[:25]

    if not texts:
        raise HTTPException(status_code=400, detail="No valid text entries found in CSV.")

    payload = BatchTextInput(texts=texts, language_code=language_code)
    return await analyze_batch(payload)
