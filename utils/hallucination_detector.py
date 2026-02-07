"""
HallucinationDetector - Detects potential AI hallucination patterns in text.
Uses heuristic analysis to identify common hallucination indicators.
"""

import re
from typing import List, Dict, Any


class HallucinationDetector:
    """Detects hallucination patterns in AI-generated text."""
    
    # Common hallucination patterns
    HALLUCINATION_PATTERNS = {
        "fabricated_citation": {
            "patterns": [
                r'(?:according to|as stated in|published in)\s+(?:a\s+)?(?:\d{4}\s+)?(?:study|paper|report|article)\s+(?:by|in|from)',
                r'\((?:[A-Z][a-z]+(?:\s+(?:et\s+al|&|and)\s*)?(?:,\s*\d{4})?)\)',
                r'(?:doi|DOI):\s*\S+',
            ],
            "weight": 0.8,
            "description": "Potentially fabricated citations or references"
        },
        "false_precision": {
            "patterns": [
                r'\b\d+\.\d{3,}\s*%',  # Overly precise percentages
                r'\bexactly\s+\d+(?:,\d{3})+',  # Suspiciously exact large numbers
                r'\b\d{1,3}(?:,\d{3}){2,}\b',  # Very specific large numbers
            ],
            "weight": 0.6,
            "description": "Suspiciously precise statistics that may be fabricated"
        },
        "temporal_inconsistency": {
            "patterns": [
                r'\b(in|since)\s+(20[3-9]\d|2[1-9]\d{2})\b',  # Future dates stated as fact
                r'\bcurrently\b.*\b(was|were)\b',  # Tense inconsistency
                r'\b(recently|just|newly)\b.*\b\d{4}\b',  # "Recently" with old dates
            ],
            "weight": 0.7,
            "description": "Temporal inconsistencies or impossible dates"
        },
        "confidence_hedging": {
            "patterns": [
                r'\b(it is (widely |generally )?(?:known|believed|accepted|understood))\b',
                r'\b(as (everyone|we all) knows?)\b',
                r'\b(obviously|clearly|undoubtedly|undeniably|certainly)\b.*\b(complex|debat|controver)',
            ],
            "weight": 0.5,
            "description": "False confidence or appeal to common knowledge"
        },
        "vague_attribution": {
            "patterns": [
                r'\b(some|many|several|numerous)\s+(experts?|scientists?|researchers?|studies)\s+(say|show|suggest|indicate|believe|claim)',
                r'\b(research|studies|evidence|data)\s+(shows?|suggests?|indicates?|proves?)\b(?!\s+that\s+\w+\s+\w+)',
                r'\bit\s+(?:has\s+been|is)\s+(?:shown|proven|demonstrated|established)\s+that\b',
            ],
            "weight": 0.6,
            "description": "Vague or unverifiable source attributions"
        },
        "absolute_claims": {
            "patterns": [
                r'\b(always|never|every|all|none|no one|everyone|nobody|impossible|guaranteed)\b',
                r'\b(the only|the first|the last|the best|the worst|the most|the least)\s+\w+\s+(in the world|ever|in history)',
            ],
            "weight": 0.5,
            "description": "Absolute claims that are rarely true in reality"
        },
        "entity_confusion": {
            "patterns": [
                r'\b([A-Z][a-z]+)\b.*\b(founded|created|invented|discovered)\b.*\b(by|in)\b',
                r'\b(CEO|founder|president|director)\s+of\s+[A-Z]',
            ],
            "weight": 0.4,
            "description": "Named entity claims that could be confused or fabricated"
        },
        "logical_inconsistency": {
            "patterns": [
                r'\b(however|but|although|despite|nevertheless)\b.*\b(therefore|thus|hence|so)\b',
                r'\b(both|neither)\b.*\b(but not|yet not|however)\b',
            ],
            "weight": 0.6,
            "description": "Potential logical contradictions within the text"
        }
    }
    
    def analyze(self, text: str, claims: List[Dict]) -> Dict[str, Any]:
        """
        Analyze text and claims for hallucination indicators.
        Returns detailed hallucination analysis.
        """
        detected_patterns = []
        pattern_scores = {}
        
        # Check each hallucination pattern
        for pattern_name, pattern_info in self.HALLUCINATION_PATTERNS.items():
            matches = []
            for regex in pattern_info["patterns"]:
                found = re.finditer(regex, text, re.IGNORECASE)
                for match in found:
                    matches.append({
                        "matched_text": match.group(),
                        "position": match.start(),
                        "context": self._get_context(text, match.start(), match.end())
                    })
            
            if matches:
                detected_patterns.append({
                    "pattern": pattern_name,
                    "description": pattern_info["description"],
                    "weight": pattern_info["weight"],
                    "matches": matches,
                    "count": len(matches)
                })
                pattern_scores[pattern_name] = pattern_info["weight"] * min(len(matches) / 3, 1.0)
        
        # Analyze claim-level indicators
        claim_analysis = self._analyze_claims(claims)
        
        # Compute overall hallucination risk
        overall_risk = self._compute_risk(pattern_scores, claim_analysis)
        
        # Generate detailed report
        return {
            "detected_patterns": detected_patterns,
            "pattern_count": len(detected_patterns),
            "total_indicators": sum(p["count"] for p in detected_patterns),
            "claim_analysis": claim_analysis,
            "overall_hallucination_risk": round(overall_risk, 1),
            "risk_breakdown": self._get_risk_breakdown(pattern_scores),
            "recommendations": self._generate_recommendations(detected_patterns, overall_risk)
        }
    
    def _get_context(self, text: str, start: int, end: int, window: int = 50) -> str:
        """Get surrounding context for a match."""
        ctx_start = max(0, start - window)
        ctx_end = min(len(text), end + window)
        prefix = "..." if ctx_start > 0 else ""
        suffix = "..." if ctx_end < len(text) else ""
        return f"{prefix}{text[ctx_start:ctx_end]}{suffix}"
    
    def _analyze_claims(self, claims: List[Dict]) -> Dict[str, Any]:
        """Analyze extracted claims for hallucination risk."""
        if not claims:
            return {"risk": "unknown", "details": "No claims extracted for analysis"}
        
        high_risk_claims = []
        low_specificity_count = 0
        absolute_count = 0
        
        for claim in claims:
            risk_factors = []
            
            # Low specificity claims are suspicious
            if claim.get("specificity") == "low":
                low_specificity_count += 1
                risk_factors.append("low_specificity")
            
            # Absolute claims
            if "absolute" in claim.get("types", []):
                absolute_count += 1
                risk_factors.append("absolute_claim")
            
            # Superlative claims
            if "superlative" in claim.get("types", []):
                risk_factors.append("superlative_claim")
            
            if risk_factors:
                high_risk_claims.append({
                    "claim": claim["text"][:100],
                    "risk_factors": risk_factors
                })
        
        return {
            "total_claims": len(claims),
            "high_risk_claims": high_risk_claims,
            "low_specificity_ratio": round(low_specificity_count / len(claims), 2) if claims else 0,
            "absolute_claims_ratio": round(absolute_count / len(claims), 2) if claims else 0
        }
    
    def _compute_risk(self, pattern_scores: Dict, claim_analysis: Dict) -> float:
        """Compute overall hallucination risk score (0-100)."""
        if not pattern_scores and not claim_analysis.get("high_risk_claims"):
            return 15.0  # Low base risk
        
        # Pattern-based risk
        pattern_risk = sum(pattern_scores.values()) / max(len(self.HALLUCINATION_PATTERNS), 1) * 100
        
        # Claim-based risk
        claim_risk = 0
        if claim_analysis.get("low_specificity_ratio", 0) > 0.5:
            claim_risk += 20
        if claim_analysis.get("absolute_claims_ratio", 0) > 0.3:
            claim_risk += 15
        claim_risk += len(claim_analysis.get("high_risk_claims", [])) * 5
        
        # Weighted combination
        overall = pattern_risk * 0.6 + min(claim_risk, 100) * 0.4
        return min(overall, 100)
    
    def _get_risk_breakdown(self, pattern_scores: Dict) -> List[Dict]:
        """Get detailed risk breakdown by category."""
        breakdown = []
        for pattern_name, score in sorted(pattern_scores.items(), key=lambda x: x[1], reverse=True):
            info = self.HALLUCINATION_PATTERNS[pattern_name]
            breakdown.append({
                "category": pattern_name.replace("_", " ").title(),
                "score": round(score * 100, 1),
                "description": info["description"]
            })
        return breakdown
    
    def _generate_recommendations(self, detected_patterns: List, risk: float) -> List[str]:
        """Generate actionable recommendations based on analysis."""
        recommendations = []
        
        pattern_names = {p["pattern"] for p in detected_patterns}
        
        if "fabricated_citation" in pattern_names:
            recommendations.append("⚠️ Verify all cited sources independently - AI models frequently fabricate citations")
        
        if "false_precision" in pattern_names:
            recommendations.append("🔢 Cross-check precise statistics with authoritative databases")
        
        if "temporal_inconsistency" in pattern_names:
            recommendations.append("📅 Check dates and temporal claims against known timelines")
        
        if "vague_attribution" in pattern_names:
            recommendations.append("🔍 Request specific source names instead of vague attributions")
        
        if "absolute_claims" in pattern_names:
            recommendations.append("⚡ Be skeptical of absolute claims (always/never/every/none)")
        
        if "entity_confusion" in pattern_names:
            recommendations.append("👤 Verify named entities, roles, and associations independently")
        
        if risk > 60:
            recommendations.append("🚨 HIGH RISK: This text should be thoroughly fact-checked before use")
        elif risk > 30:
            recommendations.append("⚠️ MODERATE RISK: Key claims should be verified with reliable sources")
        else:
            recommendations.append("✅ LOW RISK: Text appears relatively reliable, but always verify critical claims")
        
        return recommendations
