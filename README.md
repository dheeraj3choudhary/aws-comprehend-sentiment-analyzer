<div align="center">

# 🧠 Sentiment-analyzer With Amazon Comprehend
A full-stack sentiment analysis app powered by Amazon Comprehend (AWS NLP). Submit product reviews or any text and instantly get Positive, Negative, Neutral, and Mixed sentiment scores with interactive visualizations. Built with FastAPI backend, Streamlit frontend, and Docker Compose no ML model training required.

<img width="1280" height="720" alt="Sagemaker Projects (4)" src="https://github.com/user-attachments/assets/39cc1a8f-6d32-419a-94b3-cba447da3f25" />


<a href="https://www.buymeacoffee.com/Dheeraj3" target="_blank">
  <img src="https://cdn.buymeacoffee.com/buttons/v2/default-blue.png" alt="Buy Me A Coffee" height="50">
</a>

## [Subscribe](https://www.youtube.com/@dheeraj-choudhary?sub_confirmation=1) to learn more About Artificial-Intellegence, Machine-Learning, Cloud & DevOps.

<p align="center">
<a href="https://www.linkedin.com/in/dheeraj-choudhary/" target="_blank">
  <img height="100" alt="Dheeraj Choudhary | LinkedIN"  src="https://user-images.githubusercontent.com/60597290/152035581-a7c6c0c3-65c3-4160-89c0-e90ddc1e8d4e.png"/>
</a> 

<a href="https://www.youtube.com/@dheeraj-choudhary?sub_confirmation=1">
    <img height="100" src="https://user-images.githubusercontent.com/60597290/152035929-b7f75d38-e1c2-4325-a97e-7b934b8534e2.png" />
</a>    
</p>
</div>

## 🎓 What You Will Learn

This project is designed for learners who want to understand:

- How to use a **managed AWS NLP service** without training any ML models
- How to build a **FastAPI backend** that wraps an AWS SDK (boto3)
- How to build a **Streamlit frontend** with charts and file uploads
- How to **containerize** a multi-service app with Docker and Docker Compose
- How to handle **IAM credentials** and AWS region configuration safely
- How to do **single and batch text classification** via REST APIs

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Cloud NLP | Amazon Comprehend (AWS) |
| Backend | FastAPI + Uvicorn |
| AWS SDK | boto3 |
| Frontend | Streamlit |
| Charts | Plotly |
| Containerization | Docker + Docker Compose |
| Language | Python 3.11 |

---

## 📁 Project Structure

```
aws-comprehend-sentiment-analyzer/
├── .env.example                 # Template — copy to .env and fill in credentials
├── .gitignore                   # Excludes .env, __pycache__, venv, etc.
├── docker-compose.yml           # Orchestrates backend + frontend services
│
├── backend/
│   ├── .dockerignore
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py                  # FastAPI app with CORS and health check
│   ├── routers/
│   │   └── sentiment.py         # /analyze, /batch-analyze, /analyze-csv endpoints
│   ├── services/
│   │   └── comprehend.py        # boto3 wrapper for Amazon Comprehend API
│   └── models/
│       └── schemas.py           # Pydantic v2 request/response models
│
└── frontend/
    ├── .dockerignore
    ├── Dockerfile
    ├── requirements.txt
    └── app/
        ├── main.py              # Streamlit entry point, layout, sidebar navigation
        ├── pages/
        │   ├── single_analysis.py   # Single text analysis page with gauge + bar + donut charts
        │   └── batch_analysis.py    # CSV upload + manual batch entry, heatmap, download
        └── components/
            ├── charts.py            # 6 reusable Plotly chart functions
            └── history.py           # Session-scoped analysis history table
```

---

## ⚙️ How It Works

```
User (Browser)
     │
     ▼
Streamlit Frontend (port 8501)
     │  HTTP POST /api/v1/analyze
     ▼
FastAPI Backend (port 8000)
     │  boto3 SDK call
     ▼
Amazon Comprehend API (AWS)
     │  Returns sentiment + scores
     ▼
FastAPI → Streamlit → Charts rendered in browser
```

1. User enters text (or uploads a CSV) in the Streamlit UI
2. Streamlit sends a POST request to the FastAPI backend
3. FastAPI calls Amazon Comprehend via boto3
4. Comprehend returns: `POSITIVE / NEGATIVE / NEUTRAL / MIXED` + confidence scores for all four
5. FastAPI formats and returns the result as JSON
6. Streamlit renders gauge, bar, and donut charts from the scores

---

## ☁️ AWS Setup (Required)

### Step 1 — Create an IAM User

1. Go to [AWS IAM Console](https://console.aws.amazon.com/iam/)
2. Click **Users → Create User**
3. Username: `comprehend-sentiment-user` (or any name)
4. Select **Attach policies directly**
5. Attach the managed policy: **`ComprehendReadOnly`**

   Or use this minimal custom inline policy:

   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": [
           "comprehend:DetectSentiment",
           "comprehend:BatchDetectSentiment"
         ],
         "Resource": "*"
       }
     ]
   }
   ```

6. Click **Create User**

### Step 2 — Generate Access Keys

1. Open the created user → **Security credentials** tab
2. Click **Create access key**
3. Select **Application running outside AWS**
4. Copy the **Access Key ID** and **Secret Access Key** — you won't see the secret again

### Step 3 — Choose a Region

Amazon Comprehend is available in these regions (pick the closest):

| Region | Code |
|---|---|
| US East (N. Virginia) | `us-east-1` |
| US West (Oregon) | `us-west-2` |
| EU (Ireland) | `eu-west-1` |
| Asia Pacific (Singapore) | `ap-southeast-1` ← closest to India |
| Asia Pacific (Mumbai) | `ap-south-1` |

> ⚠️ Not all AWS regions support Comprehend. Use the table above to be safe.

### Step 4 — No Other AWS Setup Needed

- ✅ No EC2 instance
- ✅ No Lambda function
- ✅ No VPC or networking config
- ✅ No model training or endpoint deployment
- ✅ Amazon Comprehend is fully serverless — just API calls

---

## 🚀 Local Setup & Running

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running
- AWS credentials from the setup above

### Step 1 — Clone the Repo

```bash
git clone https://github.com/your-username/aws-comprehend-sentiment-analyzer.git
cd aws-comprehend-sentiment-analyzer
```

### Step 2 — Configure Environment

```bash
cp .env.example .env
```

Open `.env` and fill in your values:

```env
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
AWS_REGION=ap-southeast-1
```

> 🔒 Never commit your `.env` file. It is already listed in `.gitignore`.

### Step 3 — Build and Run

```bash
docker-compose up --build
```

Wait for both services to start. You should see:

```
sentiment_backend   | Uvicorn running on http://0.0.0.0:8000
sentiment_frontend  | You can now view your Streamlit app in your browser.
```

### Step 4 — Open the App

| Service | URL |
|---|---|
| Streamlit Frontend | http://localhost:8501 |
| FastAPI Swagger Docs | http://localhost:8000/docs |
| FastAPI Health Check | http://localhost:8000/health |

### Stopping the App

```bash
docker-compose down
```

---

## 📡 API Reference

### `POST /api/v1/analyze`

Analyze sentiment of a single text.

**Request body:**
```json
{
  "text": "This product is absolutely amazing!",
  "language_code": "en"
}
```

**Response:**
```json
{
  "text": "This product is absolutely amazing!",
  "sentiment": "POSITIVE",
  "scores": {
    "Positive": 0.9987,
    "Negative": 0.0003,
    "Neutral": 0.0008,
    "Mixed": 0.0002
  },
  "dominant_score": 0.9987,
  "language_code": "en"
}
```

---

### `POST /api/v1/batch-analyze`

Analyze up to 25 texts in one call.

**Request body:**
```json
{
  "texts": ["Great product!", "Terrible service.", "It was okay."],
  "language_code": "en"
}
```

**Response:**
```json
{
  "total": 3,
  "successful": 3,
  "failed": 0,
  "results": [
    {
      "index": 0,
      "text": "Great product!",
      "sentiment": "POSITIVE",
      "scores": { "Positive": 0.9965, "Negative": 0.001, "Neutral": 0.002, "Mixed": 0.0005 },
      "dominant_score": 0.9965
    }
  ]
}
```

---

### `POST /api/v1/analyze-csv`

Upload a CSV file with a `text` column. Processes up to 25 rows.

**Form data:** `file` (CSV), `language_code` (default: `en`)

**CSV format:**
```csv
text
Great product!
Terrible service.
It was okay.
```

---

## ✨ Features

### Single Analysis Page
- Free-text input (up to 5,000 characters)
- 4 quick example presets (positive, negative, neutral, mixed)
- Language selector
- **Gauge chart** — confidence meter for dominant sentiment
- **Horizontal bar chart** — all four sentiment scores
- **Donut chart** — score distribution
- Raw score details expandable panel
- Session history table (last 20 analyses, clearable)

### Batch Analysis Page
- **CSV Upload tab** — upload any CSV with a `text` column
- **Manual Entry tab** — paste multiple lines (one text per line)
- **Sentiment distribution bar chart** across all texts
- **Score heatmap** — visual comparison across all analyzed texts
- Detailed results table with all four scores per text
- **Download results as CSV** button

---

## 🌍 Supported Languages

| Language | Code |
|---|---|
| English | `en` |
| Spanish | `es` |
| French | `fr` |
| German | `de` |
| Italian | `it` |
| Portuguese | `pt` |
| Japanese | `ja` |
| Chinese (Simplified) | `zh` |
| Korean | `ko` |
| Arabic | `ar` |
| Hindi | `hi` |

---

## 💰 Free Tier & Billing

Amazon Comprehend pricing for sentiment analysis:

| Tier | Units | Cost |
|---|---|---|
| Free tier (first 12 months) | 50,000 units/month | Free |
| After free tier | per 100 units | ~$0.0001 |

> 1 unit = 100 characters. Minimum 3 units per request (300 characters billed even for short text).

**Example:** 1,000 product reviews averaging 200 characters each = ~6,000 units = well within free tier.

**Recommendation:** Set up a [CloudWatch Billing Alarm](https://console.aws.amazon.com/cloudwatch/) to get notified if costs exceed $1.

---

## 🔐 Environment Variables

| Variable | Required | Description |
|---|---|---|
| `AWS_ACCESS_KEY_ID` | ✅ Yes | IAM user access key |
| `AWS_SECRET_ACCESS_KEY` | ✅ Yes | IAM user secret key |
| `AWS_REGION` | ✅ Yes | AWS region (e.g. `ap-southeast-1`) |
| `BACKEND_HOST` | No | Defaults to `backend` (Docker service name) |
| `BACKEND_PORT` | No | Defaults to `8000` |
| `FRONTEND_PORT` | No | Defaults to `8501` |

---

## 🐛 Troubleshooting

**Frontend can't connect to backend**
- Make sure both containers started: `docker-compose ps`
- Check backend health: `curl http://localhost:8000/health`
- Ensure `depends_on` in `docker-compose.yml` is working — frontend waits for backend health check

**AWS InvalidRequestException**
- Verify the text language matches the `language_code` parameter
- Text must be between 1 and 5,000 bytes

**AWS UnrecognizedClientException / InvalidSignatureException**
- Double-check `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` in your `.env`
- Make sure there are no extra spaces or quotes around the values

**AWS is not authorized to perform comprehend:DetectSentiment**
- Your IAM user is missing the Comprehend policy
- Go back to IAM → attach `ComprehendReadOnly` to the user

**Region not supported error**
- Comprehend is not available in all AWS regions
- Switch to `us-east-1`, `us-west-2`, or `ap-southeast-1`

**Docker build fails**
- Make sure Docker Desktop is running
- Try `docker-compose down --volumes` then `docker-compose up --build`

---

## 📄 License

MIT License — free to use for learning, personal projects, and teaching.

---

> Built to teach AWS NLP integration without the complexity of model training. If you found this useful, ⭐ star the repo!
