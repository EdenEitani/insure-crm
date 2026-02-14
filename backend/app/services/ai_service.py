import json
import requests
from typing import Optional

from ..config import settings


class AIService:
    """AI service using Local Ollama"""

    def __init__(self):
        # Use local Ollama instance
        self.ollama_url = settings.ollama_url
        self.model = settings.ollama_model

    def extract_contract_terms(self, contract_text: str, insurance_company: str, product_type: str) -> dict:
        """
        Extract structured contract terms using Claude

        Args:
            contract_text: Raw OCR text from contract
            insurance_company: Insurance company name
            product_type: Type of insurance product

        Returns:
            dict: Structured contract terms with confidence scores
        """
        prompt = f"""You are an expert at analyzing insurance contracts and extracting key terms.
Analyze the following insurance contract and extract structured information.

Insurance Company: {insurance_company}
Product Type: {product_type}

Contract Text:
{contract_text[:20000]}  # Limit to avoid token limits

Please extract the following information and return it as a JSON object:

{{
  "commission_structure": {{
    "base_rate": {{"value": "X%", "confidence": 0.0-1.0, "evidence": "direct quote from contract", "page": page_number}},
    "bonus_tiers": [
      {{"threshold": amount, "rate": "X%", "confidence": 0.0-1.0, "evidence": "quote", "page": page_number}}
    ]
  }},
  "payment_terms": {{
    "frequency": {{"value": "monthly/quarterly/annual", "confidence": 0.0-1.0, "evidence": "quote", "page": page_number}},
    "delay_days": {{"value": number, "confidence": 0.0-1.0, "evidence": "quote", "page": page_number}}
  }},
  "eligibility_criteria": {{
    "min_age": {{"value": number, "confidence": 0.0-1.0, "evidence": "quote", "page": page_number}},
    "max_age": {{"value": number, "confidence": 0.0-1.0, "evidence": "quote", "page": page_number}},
    "restrictions": [
      {{"description": "text", "confidence": 0.0-1.0, "evidence": "quote", "page": page_number}}
    ]
  }},
  "coverage_details": {{
    "coverage_amount": {{"value": "amount", "confidence": 0.0-1.0, "evidence": "quote", "page": page_number}},
    "deductible": {{"value": "amount", "confidence": 0.0-1.0, "evidence": "quote", "page": page_number}},
    "key_benefits": [
      {{"description": "text", "confidence": 0.0-1.0, "evidence": "quote", "page": page_number}}
    ]
  }}
}}

IMPORTANT:
1. For each field, provide a confidence score (0.0-1.0) indicating how certain you are
2. Include the exact quote/evidence from the contract
3. Include the page number where you found the information (parse from "=== Page X ===" markers)
4. If a field is not found in the contract, use null for the value and 0.0 for confidence
5. Return ONLY valid JSON, no additional text

Your response:"""

        try:
            # Call Ollama API
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.1,  # Lower temperature for more consistent JSON
                        "num_predict": 4096
                    }
                },
                timeout=120  # 2 minutes timeout for long contracts
            )
            response.raise_for_status()

            # Extract JSON from response
            response_data = response.json()
            response_text = response_data.get("response", "")

            # Try to parse as JSON
            try:
                extracted_data = json.loads(response_text)
            except json.JSONDecodeError:
                # If not valid JSON, try to extract JSON from markdown code block
                if "```json" in response_text:
                    json_str = response_text.split("```json")[1].split("```")[0].strip()
                    extracted_data = json.loads(json_str)
                elif "```" in response_text:
                    json_str = response_text.split("```")[1].split("```")[0].strip()
                    extracted_data = json.loads(json_str)
                else:
                    raise ValueError("Could not parse JSON from Claude response")

            # Calculate average confidence score
            confidence_scores = []
            self._extract_confidence_scores(extracted_data, confidence_scores)
            avg_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.0

            return {
                "extracted_data": extracted_data,
                "confidence_score": avg_confidence
            }

        except Exception as e:
            raise Exception(f"Error extracting contract terms: {str(e)}")

    def _extract_confidence_scores(self, obj, scores_list):
        """Recursively extract confidence scores from nested dict"""
        if isinstance(obj, dict):
            if "confidence" in obj:
                scores_list.append(obj["confidence"])
            for value in obj.values():
                self._extract_confidence_scores(value, scores_list)
        elif isinstance(obj, list):
            for item in obj:
                self._extract_confidence_scores(item, scores_list)


# Global AI service instance
ai_service = AIService()
