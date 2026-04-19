# 📊 AI Auto-Struct & EDA Engine

An intelligent data structuring and Exploratory Data Analysis (EDA) tool powered by **Google Gemini AI**. Upload CSV, Excel, or even **scanned PDF** files and instantly get structured data + automated insights.

## ✨ Features

- 📄 **Smart PDF Extraction** — Handles both text-based and scanned/image PDFs via Gemini Vision
- 📊 **Automated EDA** — Full profiling report with interactive Plotly charts
- 🤖 **Chat with your Data** — Ask natural language questions about your dataset
- 🌙 **Premium Dark UI** — Glassmorphism-inspired Streamlit interface

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
cd YOUR_REPO_NAME
```

### 2. Create a virtual environment
```bash
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up your API key
Copy the example env file and add your Gemini API key:
```bash
copy .env.example .env
```
Then open `.env` and replace `your_gemini_api_key_here` with your actual key from [Google AI Studio](https://aistudio.google.com/app/apikey).

### 5. Run the app
```bash
streamlit run app.py
```

## 📁 Project Structure

```
├── app.py              # Main Streamlit application
├── extractor.py        # PDF text & vision extraction logic
├── requirements.txt    # Python dependencies
├── .env.example        # Template for environment variables
└── README.md
```

## 🔐 Environment Variables

| Variable | Description |
|---|---|
| `GEMINI_API_KEY` | Your Google Gemini API key |

> ⚠️ Never commit your `.env` file. It is excluded via `.gitignore`.
