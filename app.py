"""
FactGuard - AI Hallucination & Fact-Checking Engine
A tool that analyzes text for factual claims, detects potential hallucinations,
and provides confidence scores with detailed explanations.
"""

from flask import Flask, render_template, request, jsonify
from utils.claim_extractor import ClaimExtractor
from utils.hallucination_detector import HallucinationDetector
from utils.fact_checker import FactChecker
import json

app = Flask(__name__)

claim_extractor = ClaimExtractor()
hallucination_detector = HallucinationDetector()
fact_checker = FactChecker()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/analyze", methods=["POST"])
def analyze():
    """Full analysis pipeline: extract claims → check facts → detect hallucinations"""
    data = request.get_json()
    text = data.get("text", "")
    
    if not text.strip():
        return jsonify({"error": "No text provided"}), 400
    
    # Step 1: Extract factual claims from the text
    claims = claim_extractor.extract_claims(text)
    
    # Step 2: Analyze each claim for hallucination indicators
    hallucination_results = hallucination_detector.analyze(text, claims)
    
    # Step 3: Fact-check extracted claims
    fact_results = fact_checker.check_claims(claims)
    
    # Step 4: Compute overall trustworthiness score
    overall_score = compute_overall_score(hallucination_results, fact_results)
    
    return jsonify({
        "original_text": text,
        "claims_extracted": len(claims),
        "claims": claims,
        "hallucination_analysis": hallucination_results,
        "fact_check_results": fact_results,
        "overall_score": overall_score,
        "risk_level": get_risk_level(overall_score)
    })


@app.route("/api/quick-check", methods=["POST"])
def quick_check():
    """Quick hallucination check without full fact-checking"""
    data = request.get_json()
    text = data.get("text", "")
    
    if not text.strip():
        return jsonify({"error": "No text provided"}), 400
    
    claims = claim_extractor.extract_claims(text)
    hallucination_results = hallucination_detector.analyze(text, claims)
    
    return jsonify({
        "claims": claims,
        "hallucination_analysis": hallucination_results,
        "quick_score": hallucination_results.get("overall_hallucination_risk", 0)
    })


def compute_overall_score(hallucination_results, fact_results):
    """Compute weighted trustworthiness score (0-100)"""
    hallucination_risk = hallucination_results.get("overall_hallucination_risk", 50)
    
    fact_scores = [r.get("confidence", 50) for r in fact_results]
    avg_fact_score = sum(fact_scores) / len(fact_scores) if fact_scores else 50
    
    # Weighted: 40% hallucination analysis, 60% fact-checking
    trustworthiness = (1 - hallucination_risk / 100) * 40 + (avg_fact_score / 100) * 60
    return round(trustworthiness, 1)


def get_risk_level(score):
    """Convert score to human-readable risk level"""
    if score >= 80:
        return {"level": "LOW", "color": "#10b981", "message": "Text appears largely factual and reliable"}
    elif score >= 60:
        return {"level": "MODERATE", "color": "#f59e0b", "message": "Some claims may need verification"}
    elif score >= 40:
        return {"level": "HIGH", "color": "#f97316", "message": "Multiple potential issues detected"}
    else:
        return {"level": "CRITICAL", "color": "#ef4444", "message": "Significant hallucination indicators found"}


if __name__ == "__main__":
    app.run(debug=True, port=5000)
