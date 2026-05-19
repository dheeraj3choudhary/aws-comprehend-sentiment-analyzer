import boto3
import os
from typing import List, Dict, Any
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import HTTPException


def get_comprehend_client():
    """Initialize and return boto3 Comprehend client."""
    try:
        client = boto3.client(
            "comprehend",
            aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
            aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
            region_name=os.getenv("AWS_REGION", "ap-southeast-1"),
        )
        return client
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to initialize AWS client: {str(e)}")


def analyze_sentiment(text: str, language_code: str = "en") -> Dict[str, Any]:
    """
    Call Amazon Comprehend DetectSentiment API for a single text.
    Returns raw Comprehend response dict.
    """
    client = get_comprehend_client()
    try:
        response = client.detect_sentiment(Text=text, LanguageCode=language_code)
        return response
    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        error_msg = e.response["Error"]["Message"]
        raise HTTPException(status_code=400, detail=f"AWS Comprehend error [{error_code}]: {error_msg}")
    except BotoCoreError as e:
        raise HTTPException(status_code=500, detail=f"AWS connection error: {str(e)}")


def batch_analyze_sentiment(texts: List[str], language_code: str = "en") -> Dict[str, Any]:
    """
    Call Amazon Comprehend BatchDetectSentiment API (max 25 texts per call).
    Returns raw Comprehend batch response dict.
    """
    client = get_comprehend_client()
    try:
        # Comprehend requires each text to be ≤ 5000 bytes
        text_list = [t[:5000] for t in texts]
        response = client.batch_detect_sentiment(TextList=text_list, LanguageCode=language_code)
        return response
    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        error_msg = e.response["Error"]["Message"]
        raise HTTPException(status_code=400, detail=f"AWS Comprehend error [{error_code}]: {error_msg}")
    except BotoCoreError as e:
        raise HTTPException(status_code=500, detail=f"AWS connection error: {str(e)}")


def get_dominant_score(scores: Dict[str, float]) -> float:
    """Return the score of the dominant sentiment."""
    sentiment_map = {
        "POSITIVE": scores.get("Positive", 0),
        "NEGATIVE": scores.get("Negative", 0),
        "NEUTRAL": scores.get("Neutral", 0),
        "MIXED": scores.get("Mixed", 0),
    }
    return max(sentiment_map.values())
