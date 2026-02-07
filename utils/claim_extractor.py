"""
ClaimExtractor - Extracts factual claims from text using NLP heuristics.
Identifies statements that make verifiable assertions about the world.
"""

import re
from typing import List, Dict


class ClaimExtractor:
    """Extracts and classifies factual claims from text."""
    
    # Patterns that indicate factual claims
    CLAIM_INDICATORS = [
        # Statistical claims
        (r'\b(\d+(?:\.\d+)?)\s*(%|percent)', 'statistical'),
        (r'\b(approximately|about|roughly|nearly|over|more than|less than|around)\s+\d+', 'statistical'),
        
        # Temporal claims
        (r'\b(in|since|during|after|before)\s+\d{4}\b', 'temporal'),
        (r'\b(first|oldest|newest|latest|earliest)\b', 'temporal'),
        
        # Causal claims
        (r'\b(causes?|leads?\s+to|results?\s+in|due\s+to|because\s+of)\b', 'causal'),
        
        # Comparative claims
        (r'\b(larger|smaller|faster|slower|better|worse|more|less|greater|fewer)\s+than\b', 'comparative'),
        (r'\b(most|least|best|worst|largest|smallest|highest|lowest)\b', 'superlative'),
        
        # Definitive claims
        (r'\b(is|are|was|were)\s+(the|a)\s+\w+', 'definitional'),
        (r'\b(always|never|every|all|none|no one)\b', 'absolute'),
        
        # Attribution claims
        (r'\b(according\s+to|research\s+shows?|studies?\s+(show|suggest|indicate|found))\b', 'attributed'),
        (r'\b(scientists?|researchers?|experts?)\s+(say|believe|claim|found|discovered)\b', 'attributed'),
        
        # Quantitative claims
        (r'\b\d+(?:,\d{3})*(?:\.\d+)?\s+(people|users|countries|companies|million|billion|trillion)\b', 'quantitative'),
    ]
    
    # Patterns that indicate non-claims (opinions, questions, etc.)
    NON_CLAIM_PATTERNS = [
        r'^\s*(I think|I believe|In my opinion|It seems|Maybe|Perhaps|Probably)',
        r'\?\s*$',  # Questions
        r'^\s*(Should|Could|Would|Might|May)\b',
        r'^\s*(Let\'s|Let us|We should)\b',
    ]
    
    def extract_claims(self, text: str) -> List[Dict]:
        """
        Extract factual claims from text.
        Returns list of claim objects with text, type, and confidence.
        """
        sentences = self._split_sentences(text)
        claims = []
        
        for i, sentence in enumerate(sentences):
            sentence = sentence.strip()
            if len(sentence) < 10:
                continue
                
            # Skip non-claims
            if self._is_non_claim(sentence):
                continue
            
            # Check for claim indicators
            claim_types = self._classify_claim(sentence)
            
            if claim_types:
                confidence = self._compute_claim_confidence(sentence, claim_types)
                claims.append({
                    "id": f"claim_{i+1}",
                    "text": sentence,
                    "types": claim_types,
                    "confidence": confidence,
                    "position": i,
                    "verifiable": confidence > 0.4,
                    "specificity": self._assess_specificity(sentence)
                })
        
        return claims
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences using regex."""
        # Handle common abbreviations
        text = re.sub(r'(Mr|Mrs|Ms|Dr|Prof|Sr|Jr|vs|etc|e\.g|i\.e)\.\s', r'\1<PERIOD> ', text)
        sentences = re.split(r'[.!;]\s+|\n+', text)
        sentences = [s.replace('<PERIOD>', '.') for s in sentences]
        return [s.strip() for s in sentences if s.strip()]
    
    def _is_non_claim(self, sentence: str) -> bool:
        """Check if sentence is not a factual claim."""
        for pattern in self.NON_CLAIM_PATTERNS:
            if re.search(pattern, sentence, re.IGNORECASE):
                return True
        return False
    
    def _classify_claim(self, sentence: str) -> List[str]:
        """Classify the type of claim in a sentence."""
        types = []
        for pattern, claim_type in self.CLAIM_INDICATORS:
            if re.search(pattern, sentence, re.IGNORECASE):
                if claim_type not in types:
                    types.append(claim_type)
        return types
    
    def _compute_claim_confidence(self, sentence: str, claim_types: List[str]) -> float:
        """Compute confidence that this is a verifiable factual claim."""
        score = 0.3  # Base score for having claim indicators
        
        # More claim types = higher confidence
        score += min(len(claim_types) * 0.15, 0.4)
        
        # Specific numbers increase confidence
        if re.search(r'\b\d+(?:\.\d+)?', sentence):
            score += 0.1
        
        # Named entities increase confidence
        if re.search(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+', sentence):
            score += 0.1
        
        # Attributed claims are more specific
        if 'attributed' in claim_types:
            score += 0.1
        
        return min(round(score, 2), 1.0)
    
    def _assess_specificity(self, sentence: str) -> str:
        """Assess how specific/vague a claim is."""
        specificity_score = 0
        
        # Check for specific numbers
        if re.search(r'\b\d+(?:\.\d+)?', sentence):
            specificity_score += 2
        
        # Check for named entities
        if re.search(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+', sentence):
            specificity_score += 2
        
        # Check for dates
        if re.search(r'\b\d{4}\b|\b(January|February|March|April|May|June|July|August|September|October|November|December)\b', sentence):
            specificity_score += 2
        
        # Check for vague language
        vague_words = ['some', 'many', 'few', 'several', 'often', 'sometimes', 'various', 'numerous']
        for word in vague_words:
            if re.search(rf'\b{word}\b', sentence, re.IGNORECASE):
                specificity_score -= 1
        
        if specificity_score >= 4:
            return "high"
        elif specificity_score >= 2:
            return "medium"
        else:
            return "low"
