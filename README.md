# 🛡️ FactGuard - AI Hallucination & Fact-Checking Engine

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)](https://flask.palletsprojects.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Combat AI hallucinations and misinformation with intelligent fact-checking.**

FactGuard is an NLP-powered engine that analyzes text for factual claims, detects common AI hallucination patterns, and provides comprehensive trustworthiness scores with actionable insights.

## 🎯 Problem It Solves

AI models frequently generate convincing but false information (hallucinations). FactGuard helps:
- **Content creators** verify AI-generated content before publishing
- **Journalists** quickly assess claims in articles
- **Researchers** identify potential fabricated citations
- **Educators** teach critical thinking about AI outputs
- **Anyone** who wants to verify information they read online

## 🚀 Features

- **Claim Extraction** — Automatically identifies verifiable factual claims using NLP patterns
- **Hallucination Detection** — Detects 8+ categories of hallucination patterns:
  - Fabricated citations & references
  - False precision in statistics
  - Temporal inconsistencies
  - Vague attributions
  - Absolute claims
  - Logical inconsistencies
  - Entity confusion
  - Confidence hedging
- **Fact Verification** — Checks claims against known facts and misconceptions database
- **Trust Score** — Weighted overall trustworthiness score (0-100)
- **Risk Breakdown** — Visual breakdown of risk factors
- **Actionable Recommendations** — Specific suggestions for verification

## 🛠️ Tech Stack

- **Backend:** Python, Flask
- **NLP:** Custom regex-based claim extraction & pattern matching
- **Frontend:** HTML5, Tailwind CSS, Vanilla JavaScript
- **Architecture:** Modular pipeline (Extract → Detect → Verify → Score)

## 📦 Installation

```bash
git clone https://github.com/IncineratorR/factguard.git
cd factguard
pip install -r requirements.txt
python app.py
```

Open `http://localhost:5000` in your browser.

## 📖 How It Works

1. **Input** — Paste any text (AI output, article, social media post)
2. **Extraction** — NLP engine identifies factual claims (statistical, temporal, causal, etc.)
3. **Detection** — Hallucination detector scans for 8 pattern categories
4. **Verification** — Fact checker cross-references against known facts & misconceptions
5. **Scoring** — Weighted algorithm produces trust score with risk breakdown
6. **Report** — Detailed analysis with highlighted issues and recommendations

## 📄 License

MIT License — free to use, modify, and distribute.
