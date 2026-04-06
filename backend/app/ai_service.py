from sqlalchemy.orm import Session
from . import models, schemas

class AITicketAnalyzer:
    @staticmethod
    def analyze_ticket(title: str, description: str, db: Session):
        return schemas.AIAnalysisResult(
            category="other",
            ai_summary=f"Mock analysis: {description[:100]}",
            severity="medium",
            recommended_resolution_path="Assign to department",
            sentiment="neutral",
            suggested_department="General",
            suggested_employee_id=None,
            confidence_score=50,
            estimated_resolution_time=24
        )
    
    @staticmethod
    def generate_auto_response(title: str, description: str, ai_summary: str) -> str:
        return f"Mock auto-response for: {title}\n\n---\nWas this helpful?"