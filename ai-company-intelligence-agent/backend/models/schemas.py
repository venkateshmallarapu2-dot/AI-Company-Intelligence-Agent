"""
Pydantic schemas for request/response validation.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class AnalysisType(str, Enum):
    """Types of analysis available."""
    GENERAL = "general"
    FINANCIAL = "financial"
    COMPETITIVE = "competitive"
    SENTIMENT = "sentiment"
    SWOT = "swot"
    MARKET_OPPORTUNITY = "market_opportunity"


class CompanyQuery(BaseModel):
    """Request schema for company analysis."""
    company_name: str = Field(..., description="Name of the company to analyze")
    analysis_types: List[AnalysisType] = Field(
        default=[AnalysisType.GENERAL],
        description="Types of analysis to perform"
    )
    include_competitors: bool = Field(default=True, description="Include competitor analysis")
    time_period: Optional[str] = Field(default="1y", description="Time period for analysis (1m, 3m, 6m, 1y, 2y)")


class ChatMessage(BaseModel):
    """Chat message schema."""
    role: str = Field(..., description="Role of the message sender (user/assistant/system)")
    content: str = Field(..., description="Message content")
    timestamp: Optional[datetime] = Field(default_factory=datetime.utcnow)


class ChatRequest(BaseModel):
    """Request schema for chat."""
    message: str = Field(..., description="User's message")
    session_id: Optional[str] = Field(default=None, description="Chat session ID")
    company_context: Optional[str] = Field(default=None, description="Company context for the chat")
    history: Optional[List[ChatMessage]] = Field(default=[], description="Chat history")


class ChatResponse(BaseModel):
    """Response schema for chat."""
    response: str = Field(..., description="Agent's response")
    session_id: str = Field(..., description="Chat session ID")
    sources: Optional[List[Dict[str, Any]]] = Field(default=[], description="Source references")
    metadata: Optional[Dict[str, Any]] = Field(default={}, description="Additional metadata")


class DocumentUpload(BaseModel):
    """Document upload metadata."""
    filename: str = Field(..., description="Original filename")
    company_name: Optional[str] = Field(default=None, description="Associated company name")
    document_type: Optional[str] = Field(default=None, description="Type of document (annual_report, presentation, etc.)")


class DocumentUploadResponse(BaseModel):
    """Response after document upload."""
    document_id: str = Field(..., description="Unique document ID")
    filename: str
    status: str = Field(..., description="Processing status")
    chunks_created: int = Field(..., description="Number of chunks created")
    message: str


class CompanyProfile(BaseModel):
    """Basic company profile information."""
    name: str
    industry: Optional[str] = None
    sector: Optional[str] = None
    description: Optional[str] = None
    founded: Optional[str] = None
    headquarters: Optional[str] = None
    website: Optional[str] = None
    employees: Optional[str] = None
    revenue: Optional[str] = None
    market_cap: Optional[str] = None


class FinancialMetrics(BaseModel):
    """Financial metrics for a company."""
    revenue: Optional[str] = None
    revenue_growth: Optional[str] = None
    profit_margin: Optional[str] = None
    ebitda: Optional[str] = None
    market_cap: Optional[str] = None
    pe_ratio: Optional[str] = None
    debt_to_equity: Optional[str] = None
    cash_flow: Optional[str] = None


class CompetitorInfo(BaseModel):
    """Competitor information."""
    name: str
    similarity_score: Optional[float] = None
    market_position: Optional[str] = None
    key_differentiators: Optional[List[str]] = None


class SentimentAnalysis(BaseModel):
    """Sentiment analysis results."""
    overall_sentiment: str = Field(..., description="positive, negative, or neutral")
    sentiment_score: float = Field(..., description="Score from -1 to 1")
    positive_mentions: List[str] = Field(default=[], description="Positive aspects mentioned")
    negative_mentions: List[str] = Field(default=[], description="Negative aspects mentioned")
    news_sentiment: Optional[str] = None
    customer_sentiment: Optional[str] = None


class SWOTAnalysis(BaseModel):
    """SWOT analysis results."""
    strengths: List[str] = Field(default=[], description="Company strengths")
    weaknesses: List[str] = Field(default=[], description="Company weaknesses")
    opportunities: List[str] = Field(default=[], description="Market opportunities")
    threats: List[str] = Field(default=[], description="External threats")


class CompanyAnalysisResponse(BaseModel):
    """Complete analysis response."""
    company_profile: CompanyProfile
    financial_metrics: Optional[FinancialMetrics] = None
    competitors: Optional[List[CompetitorInfo]] = None
    sentiment_analysis: Optional[SentimentAnalysis] = None
    swot_analysis: Optional[SWOTAnalysis] = None
    key_insights: List[str] = Field(default=[], description="Key takeaways")
    recommendations: List[str] = Field(default=[], description="Strategic recommendations")
    sources: List[Dict[str, Any]] = Field(default=[], description="Data sources used")
    generated_at: datetime = Field(default_factory=datetime.utcnow)


class ReportRequest(BaseModel):
    """Request to generate a report."""
    company_name: str
    analysis_data: Dict[str, Any]
    report_format: str = Field(default="markdown", description="markdown, pdf, or json")


class ReportResponse(BaseModel):
    """Response with generated report."""
    report_id: str
    company_name: str
    report_format: str
    content: Optional[str] = None  # For markdown/text
    download_url: Optional[str] = None  # For PDF
    generated_at: datetime = Field(default_factory=datetime.utcnow)
