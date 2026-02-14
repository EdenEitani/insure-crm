from sqlalchemy.orm import Session
from typing import List, Dict, Any
import uuid

from ..models.contract import Contract
from ..models.contract_terms import ContractTerms
from ..models.lead import Lead
from ..services.vector_service import vector_service


class RecommendationEngine:
    """
    Recommendation engine for ranking insurance products

    Scoring factors:
    1. Commission rate (weight: 0.3)
    2. Bonus potential (weight: 0.2)
    3. Lead profile match (weight: 0.3)
    4. Payment terms (weight: 0.1)
    5. Coverage match (weight: 0.1)
    """

    def __init__(self):
        self.weights = {
            "commission": 0.3,
            "bonus": 0.2,
            "profile_match": 0.3,
            "payment_terms": 0.1,
            "coverage": 0.1
        }

    def generate_recommendations(
        self,
        db: Session,
        lead: Lead,
        agency_id: uuid.UUID,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Generate product recommendations for a lead

        Args:
            db: Database session
            lead: Lead to generate recommendations for
            agency_id: Agency ID
            limit: Number of recommendations to return

        Returns:
            List of ranked products with scores and explanations
        """
        # Get all verified contracts for the agency
        contracts = db.query(Contract).filter(
            Contract.agency_id == agency_id,
            Contract.is_verified == True
        ).all()

        if not contracts:
            return []

        # Score each contract
        scored_products = []
        for contract in contracts:
            # Get contract terms
            terms = db.query(ContractTerms).filter(
                ContractTerms.contract_id == contract.id
            ).first()

            if not terms:
                continue

            # Calculate scores
            score, reasons, evidence = self._score_contract(
                db=db,
                contract=contract,
                terms=terms,
                lead=lead
            )

            scored_products.append({
                "rank": 0,  # Will be set after sorting
                "contract_id": str(contract.id),
                "insurance_company": contract.insurance_company,
                "product_type": contract.product_type,
                "score": round(score, 2),
                "reasons": reasons,
                "evidence": evidence
            })

        # Sort by score descending
        scored_products.sort(key=lambda x: x["score"], reverse=True)

        # Assign ranks
        for idx, product in enumerate(scored_products[:limit], start=1):
            product["rank"] = idx

        return scored_products[:limit]

    def _score_contract(
        self,
        db: Session,
        contract: Contract,
        terms: ContractTerms,
        lead: Lead
    ) -> tuple[float, List[str], List[Dict[str, Any]]]:
        """
        Score a contract for a specific lead

        Returns:
            tuple: (total_score, reasons, evidence)
        """
        extracted = terms.extracted_data
        reasons = []
        evidence = []
        scores = {}

        # 1. Commission score
        commission_score = self._score_commission(extracted, reasons, evidence)
        scores["commission"] = commission_score

        # 2. Bonus score
        bonus_score = self._score_bonus(extracted, reasons, evidence)
        scores["bonus"] = bonus_score

        # 3. Profile match score
        profile_score = self._score_profile_match(extracted, lead, reasons, evidence)
        scores["profile_match"] = profile_score

        # 4. Payment terms score
        payment_score = self._score_payment_terms(extracted, reasons, evidence)
        scores["payment_terms"] = payment_score

        # 5. Coverage score
        coverage_score = self._score_coverage(extracted, lead, reasons, evidence)
        scores["coverage"] = coverage_score

        # Calculate weighted total
        total_score = sum(
            scores[key] * self.weights[key]
            for key in scores
        ) * 100  # Scale to 0-100

        return total_score, reasons[:3], evidence  # Top 3 reasons

    def _score_commission(self, extracted: dict, reasons: List[str], evidence: List[Dict]) -> float:
        """Score based on commission rate"""
        commission_struct = extracted.get("commission_structure", {})
        base_rate = commission_struct.get("base_rate", {})

        if not base_rate or not base_rate.get("value"):
            return 0.0

        try:
            # Parse commission rate (e.g., "8%" -> 8.0)
            rate_str = base_rate.get("value", "0%")
            rate = float(rate_str.replace("%", ""))

            # Normalize: 0-15% commission -> 0.0-1.0 score
            score = min(rate / 15.0, 1.0)

            if rate >= 8:
                reasons.append(f"High commission rate ({rate}%)")
                if base_rate.get("evidence"):
                    evidence.append({
                        "quote": base_rate.get("evidence"),
                        "page": base_rate.get("page"),
                        "reason": "High commission"
                    })

            return score
        except (ValueError, TypeError):
            return 0.0

    def _score_bonus(self, extracted: dict, reasons: List[str], evidence: List[Dict]) -> float:
        """Score based on bonus potential"""
        commission_struct = extracted.get("commission_structure", {})
        bonus_tiers = commission_struct.get("bonus_tiers", [])

        if not bonus_tiers:
            return 0.0

        # Score based on number and value of bonus tiers
        score = min(len(bonus_tiers) / 3.0, 1.0)  # More tiers = better

        if bonus_tiers:
            reasons.append(f"Multiple bonus tiers available ({len(bonus_tiers)} tiers)")
            if bonus_tiers[0].get("evidence"):
                evidence.append({
                    "quote": bonus_tiers[0].get("evidence"),
                    "page": bonus_tiers[0].get("page"),
                    "reason": "Bonus structure"
                })

        return score

    def _score_profile_match(self, extracted: dict, lead: Lead, reasons: List[str], evidence: List[Dict]) -> float:
        """Score based on how well product matches lead profile"""
        eligibility = extracted.get("eligibility_criteria", {})
        profile = lead.profile_data

        score = 0.0
        matches = 0
        total_checks = 0

        # Check age eligibility
        if "age" in profile:
            lead_age = profile["age"]
            min_age = eligibility.get("min_age", {}).get("value")
            max_age = eligibility.get("max_age", {}).get("value")

            total_checks += 1
            if min_age and max_age:
                if min_age <= lead_age <= max_age:
                    matches += 1
                    reasons.append(f"Matches lead age group ({lead_age} years)")
                    if eligibility.get("min_age", {}).get("evidence"):
                        evidence.append({
                            "quote": eligibility["min_age"]["evidence"],
                            "page": eligibility["min_age"].get("page"),
                            "reason": "Age eligibility"
                        })

        # More sophisticated matching can be added here
        # (property value, coverage needs, etc.)

        if total_checks > 0:
            score = matches / total_checks

        return score

    def _score_payment_terms(self, extracted: dict, reasons: List[str], evidence: List[Dict]) -> float:
        """Score based on payment terms"""
        payment = extracted.get("payment_terms", {})
        frequency = payment.get("frequency", {}).get("value", "").lower()

        # Prefer monthly payments (better cash flow for agent)
        if frequency == "monthly":
            reasons.append("Monthly commission payments")
            if payment.get("frequency", {}).get("evidence"):
                evidence.append({
                    "quote": payment["frequency"]["evidence"],
                    "page": payment["frequency"].get("page"),
                    "reason": "Payment frequency"
                })
            return 1.0
        elif frequency == "quarterly":
            return 0.7
        elif frequency == "annual":
            return 0.5

        return 0.5  # Default

    def _score_coverage(self, extracted: dict, lead: Lead, reasons: List[str], evidence: List[Dict]) -> float:
        """Score based on coverage details"""
        coverage = extracted.get("coverage_details", {})
        key_benefits = coverage.get("key_benefits", [])

        # Score based on number of benefits
        if key_benefits:
            reasons.append(f"Comprehensive coverage ({len(key_benefits)} key benefits)")
            return min(len(key_benefits) / 5.0, 1.0)

        return 0.5


# Global recommendation engine instance
recommendation_engine = RecommendationEngine()
