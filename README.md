# 🛒 Acme Product Review Intelligence Dashboard

An AI-powered review analytics dashboard for Acme Retail. Upload customer reviews as a CSV and get structured sentiment classification, topic detection, and one-line summaries — all running locally using Mistral via Ollama.

---

## 🧠 Tech Stack

| Layer         | Technology               |
|---------------|--------------------------|
| LLM           | Mistral (via Ollama)     |
| Backend       | FastAPI + Uvicorn        |
| Frontend      | Streamlit                |
| Data Handling | Pandas                   |
| Visualization | Streamlit bar charts     |
| Language      | Python 3.10+             |

---

## 📁 Project Structure

```
review-analyzer-acme/
│
├── backend/
│   ├── __init__.py
│   └── main.py               # FastAPI: /analyze/ endpoint
│
├── frontend/
│   └── app.py                # Streamlit dashboard with charts & filters
│
├── data/
│   └── sample_reviews.csv    # 10 sample reviews to test with
│
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/review-analyzer-acme.git
cd review-analyzer-acme
```

### 2. Create and Activate Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Ollama & Pull Mistral

- Download Ollama: https://ollama.com
- Pull the model:

```bash
ollama pull mistral
```

---

## 🚀 Running the App

Open **two separate terminals**:

**Terminal 1 — Start the Backend:**

```bash
uvicorn backend.main:app --reload
```

**Terminal 2 — Start the Frontend:**

```bash
streamlit run frontend/app.py
```

Then open `http://localhost:8501` and upload `data/sample_reviews.csv` to test.

---

## 📄 CSV Format

Your CSV must include these columns:

| Column         | Description                      |
|----------------|----------------------------------|
| `product_name` | Name of the product              |
| `review_text`  | Full customer review text        |
| `product_id`   | *(optional)* Product identifier  |

---

## 📌 API Endpoints

| Method | Endpoint    | Description                              |
|--------|-------------|------------------------------------------|
| GET    | `/`         | Health check                             |
| POST   | `/analyze/` | Analyze a single review text             |

### Example Response

```json
{
  "sentiment": "Negative",
  "topic": "Delivery & Shipping",
  "summary": "Customer praised product quality but was frustrated by a 3-week delivery delay."
}
```

---

## ✅ Features

- Upload any CSV with product reviews
- Per-review: Sentiment, Topic, and One-line Summary
- KPI metrics: total, positive, neutral, negative counts
- Side-by-side bar charts: sentiment distribution + top topics
- Sentiment filter on the results table
- Downloadable results CSV (`acme_review_insights.csv`)
- Configurable delay between API calls (prevents Ollama overload)
- Progress bar with live status per review

---

## 🛠️ Troubleshooting

| Issue | Fix |
|---|---|
| Backend not connecting | Run `uvicorn backend.main:app --reload` |
| Ollama not responding | Run `ollama serve` and check `ollama list` |
| Topics look inconsistent | Mistral is prompted with a fixed label list — responses are normalized |
| Analysis is slow | Each review makes 3 Ollama calls; use the delay slider to avoid overload |
| CSV upload fails | Ensure columns `product_name` and `review_text` exist |
