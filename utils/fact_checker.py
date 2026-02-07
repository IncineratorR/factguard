"""
FactChecker - Verifies factual claims using knowledge bases and heuristic analysis.
Provides confidence scores and explanations for each claim.
"""

import re
from typing import List, Dict, Any
from datetime import datetime


class FactChecker:
    """Checks factual claims using built-in knowledge and heuristic analysis."""
    
    # Known facts database (extensible)
    KNOWN_FACTS = {
        "earth_age": {
            "claim_patterns": [r"earth.*(\d[\d,.]+)\s*(years?|billion|million)\s*old"],
            "valid_range": (4.5e9, 4.6e9),
            "unit": "years",
            "source": "Geological evidence (radiometric dating)"
        },
        "speed_of_light": {
            "claim_patterns": [r"speed of light.*?(\d[\d,.]+)\s*(km/s|m/s|mph)"],
            "valid_values": {"km/s": 299792, "m/s": 299792458},
            "source": "Physics constant (NIST)"
        },
        "world_population": {
            "claim_patterns": [r"world.*population.*?(\d[\d,.]+)\s*(billion|million)"],
            "valid_range": (7.5e9, 8.5e9),
            "unit": "people",
            "source": "UN Population Division estimates"
        },
        "water_boiling": {
            "claim_patterns": [r"water.*boil.*?(\d+)\s*°?\s*(C|F|celsius|fahrenheit)"],
            "valid_values": {"C": 100, "celsius": 100, "F": 212, "fahrenheit": 212},
            "source": "Chemistry (at sea level, 1 atm)"
        }
    }
    
    # Logical consistency rules
    CONSISTENCY_RULES = [
        {
            "name": "percentage_bounds",
            "pattern": r"(\d+(?:\.\d+)?)\s*%",
            "check": lambda val: 0 <= float(val) <= 100,
            "message": "Percentage values should be between 0 and 100"
        },
        {
            "name": "future_dates_as_fact",
            "pattern": r"\b(in|since|during)\s+(20[3-9]\d|2[1-9]\d{2})",
            "check": lambda val: int(val) <= datetime.now().year,
            "message": "References future dates as established facts"
        },
        {
            "name": "negative_counts",
            "pattern": r"(-\d+)\s*(people|users|items|countries|companies)",
            "check": lambda val: int(val) >= 0,
            "message": "Count values cannot be negative"
        }
    ]
    
    # Common false claims database
    KNOWN_MISCONCEPTIONS = [
        {
            "patterns": [r"humans?\s+(?:only\s+)?use\s+(?:only\s+)?10\s*%?\s*of\s+(?:their\s+)?brain"],
            "verdict": "FALSE",
            "explanation": "This is a popular myth. Brain imaging shows all areas of the brain have function.",
            "source": "Neurological research"
        },
        {
            "patterns": [r"great\s+wall.*(?:visible|seen).*(?:space|moon|orbit)"],
            "verdict": "FALSE",
            "explanation": "The Great Wall of China is not visible from space with the naked eye.",
            "source": "NASA"
        },
        {
            "patterns": [r"goldfish.*(?:3|three)\s*second\s*memory"],
            "verdict": "FALSE",
            "explanation": "Goldfish can remember things for months, not just 3 seconds.",
            "source": "Animal behavior research"
        },
        {
            "patterns": [r"lightning\s+(?:never|doesn'?t)\s+strike.*(?:same|twice)"],
            "verdict": "FALSE",
            "explanation": "Lightning frequently strikes the same place multiple times.",
            "source": "NOAA"
        },
        {
            "patterns": [r"(?:we|humans?)\s+swallow.*(\d+)\s*spiders?\s*(?:per\s+)?year.*sleep"],
            "verdict": "FALSE",
            "explanation": "This is an internet myth with no scientific basis.",
            "source": "Scientific American"
        }
    ]
    
    def check_claims(self, claims: List[Dict]) -> List[Dict]:
        """Check a list of extracted claims for factual accuracy."""
        results = []
        
        for claim in claims:
            result = self._check_single_claim(claim)
            results.append(result)
        
        return results
    
    def _check_single_claim(self, claim: Dict) -> Dict:
        """Analyze a single claim for factual accuracy."""
        text = claim.get("text", "")
        
        # Check against known misconceptions
        misconception = self._check_misconceptions(text)
        if misconception:
            return {
                "claim_id": claim.get("id"),
                "claim_text": text,
                "verdict": misconception["verdict"],
                "confidence": 95,
                "explanation": misconception["explanation"],
                "source": misconception["source"],
                "check_type": "known_misconception"
            }
        
        # Check against known facts
        fact_check = self._check_known_facts(text)
        if fact_check:
            return {
                "claim_id": claim.get("id"),
                "claim_text": text,
                **fact_check,
                "check_type": "known_fact"
            }
        
        # Check logical consistency
        consistency = self._check_consistency(text)
        if consistency:
            return {
                "claim_id": claim.get("id"),
                "claim_text": text,
                **consistency,
                "check_type": "logical_consistency"
            }
        
        # Heuristic analysis for unverified claims
        return self._heuristic_analysis(claim)
    
    def _check_misconceptions(self, text: str) -> Dict | None:
        """Check if the claim matches a known misconception."""
        for misconception in self.KNOWN_MISCONCEPTIONS:
            for pattern in misconception["patterns"]:
                if re.search(pattern, text, re.IGNORECASE):
                    return misconception
        return None
    
    def _check_known_facts(self, text: str) -> Dict | None:
        """Check claim against known facts database."""
        for fact_name, fact_info in self.KNOWN_FACTS.items():
            for pattern in fact_info["claim_patterns"]:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    try:
                        value = float(match.group(1).replace(",", ""))
                        unit = match.group(2).lower() if len(match.groups()) > 1 else ""
                        
                        # Check against valid range
                        if "valid_range" in fact_info:
                            low, high = fact_info["valid_range"]
                            # Handle unit conversion
                            if "billion" in unit:
                                value *= 1e9
                            elif "million" in unit:
                                value *= 1e6
                            
                            if low <= value <= high:
                                return {
                                    "verdict": "LIKELY TRUE",
                                    "confidence": 85,
                                    "explanation": f"Value {value:,.0f} falls within expected range ({low:,.0f} - {high:,.0f})",
                                    "source": fact_info["source"]
                                }
                            else:
                                return {
                                    "verdict": "LIKELY FALSE",
                                    "confidence": 80,
                                    "explanation": f"Value {value:,.0f} falls outside expected range ({low:,.0f} - {high:,.0f})",
                                    "source": fact_info["source"]
                                }
                        
                        # Check against valid values
                        if "valid_values" in fact_info:
                            expected = fact_info["valid_values"].get(unit)
                            if expected:
                                tolerance = expected * 0.01
                                if abs(value - expected) <= tolerance:
                                    return {
                                        "verdict": "TRUE",
                                        "confidence": 95,
                                        "explanation": f"Value matches known constant ({expected} {unit})",
                                        "source": fact_info["source"]
                                    }
                                else:
                                    return {
                                        "verdict": "FALSE",
                                        "confidence": 90,
                                        "explanation": f"Value {value} doesn't match known constant ({expected} {unit})",
                                        "source": fact_info["source"]
                                    }
                    except (ValueError, IndexError):
                        continue
        return None
    
    def _check_consistency(self, text: str) -> Dict | None:
        """Check logical consistency of claims."""
        for rule in self.CONSISTENCY_RULES:
            match = re.search(rule["pattern"], text)
            if match:
                try:
                    value = match.group(1) if "(" in rule["pattern"] else match.group(0)
                    # Extract the numeric part for future date check
                    if rule["name"] == "future_dates_as_fact":
                        value = match.group(2)
                    
                    if not rule["check"](value):
                        return {
                            "verdict": "INCONSISTENT",
                            "confidence": 75,
                            "explanation": rule["message"],
                            "source": "Logical analysis"
                        }
                except (ValueError, IndexError):
                    continue
        return None
    
    def _heuristic_analysis(self, claim: Dict) -> Dict:
        """Perform heuristic analysis when no definitive check is available."""
        text = claim.get("text", "")
        confidence = 50  # Base uncertainty
        factors = []
        
        # High specificity increases perceived reliability
        if claim.get("specificity") == "high":
            confidence += 10
            factors.append("Contains specific details")
        elif claim.get("specificity") == "low":
            confidence -= 10
            factors.append("Lacks specific details")
        
        # Attribution increases reliability
        if "attributed" in claim.get("types", []):
            confidence += 10
            factors.append("Contains source attribution")
        
        # Absolute claims decrease reliability
        if "absolute" in claim.get("types", []):
            confidence -= 15
            factors.append("Contains absolute language")
        
        # Superlatives decrease reliability
        if "superlative" in claim.get("types", []):
            confidence -= 10
            factors.append("Contains superlative claims")
        
        # Very specific numbers without sources are suspicious
        if re.search(r'\b\d{4,}\b', text) and "attributed" not in claim.get("types", []):
            confidence -= 10
            factors.append("Specific numbers without attribution")
        
        confidence = max(10, min(90, confidence))
        
        verdict = "UNVERIFIED"
        if confidence >= 65:
            verdict = "PLAUSIBLE"
        elif confidence <= 35:
            verdict = "SUSPICIOUS"
        
        return {
            "claim_id": claim.get("id"),
            "claim_text": text,
            "verdict": verdict,
            "confidence": confidence,
            "explanation": f"Heuristic analysis based on: {'; '.join(factors)}" if factors else "Unable to verify - recommend manual fact-checking",
            "source": "Heuristic analysis",
            "check_type": "heuristic",
            "factors": factors
        }
