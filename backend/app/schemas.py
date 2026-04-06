from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from .models import TicketStatus, Severity, Category, Sentiment

# Employee Schemas
class EmployeeBase(BaseModel):
    name: str
    email: str
    department: str
    role: str
    skill_tags: str
    avg_resolution_time: float = 0.0
    current_ticket_load: int = 0
    availability_status: str = "Available"
    is_active: bool = True

class EmployeeCreate(EmployeeBase):
    pass

class EmployeeResponse(EmployeeBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Ticket Schemas
class TicketCreate(BaseModel):
    title: str
    description: str
    user_email: str

class AIAnalysisResult(BaseModel):
    category: Category
    ai_summary: str
    severity: Severity
    recommended_resolution_path: str  # "Auto-resolve" or "Assign to department"
    sentiment: Sentiment
    suggested_department: Optional[str] = None
    suggested_employee_id: Optional[int] = None
    confidence_score: float = Field(ge=0, le=100)
    estimated_resolution_time: int  # in hours

class TicketResponse(BaseModel):
    id: int
    title: str
    description: str
    user_email: str
    category: Category
    ai_summary: str
    severity: Severity
    resolution_path: str
    sentiment: Sentiment
    suggested_department: Optional[str]
    suggested_employee_id: Optional[int]
    confidence_score: float
    estimated_resolution_time: int
    status: TicketStatus
    assignee_id: Optional[int]
    assignee: Optional[EmployeeResponse]
    auto_resolved: bool
    auto_response: Optional[str]
    auto_resolution_feedback: Optional[bool]
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class TicketUpdate(BaseModel):
    status: Optional[TicketStatus] = None
    assignee_id: Optional[int] = None

class InternalNoteCreate(BaseModel):
    note: str
    created_by: str

class AutoResolutionFeedback(BaseModel):
    helpful: bool

# Analytics Schemas
class DepartmentLoad(BaseModel):
    department: str
    open_tickets: int
    resolved_tickets: int

class AnalyticsResponse(BaseModel):
    total_tickets: int
    open_tickets: int
    resolved_tickets: int
    auto_resolved_tickets: int
    escalated_tickets: int
    department_breakdown: List[DepartmentLoad]
    avg_resolution_time_by_dept: dict
    top_categories: List[dict]
    auto_resolution_success_rate: float