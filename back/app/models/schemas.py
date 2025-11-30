from pydantic import BaseModel, Field, validator
from typing import Optional, Literal
from datetime import datetime
from enum import Enum


# Enums
class DocumentFormat(str, Enum):
    """Supported document formats"""
    TYPST = "typst"
    LATEX = "latex"


class OutputFormat(str, Enum):
    """Supported output formats"""
    PDF = "pdf"
    PNG = "png"


# Compilation Schemas
class CompileRequest(BaseModel):
    """Request model for document compilation"""
    source: str = Field(..., description="Typst or LaTeX source code",
                        min_length=1, max_length=50000)
    format: DocumentFormat = Field(...,
                                   description="Source document format (typst/latex)")
    output_format: OutputFormat = Field(
        default=OutputFormat.PDF, description="Desired output format")

    @validator('source')
    def validate_source(cls, v):
        if not v or not v.strip():
            raise ValueError("Source code cannot be empty")
        return v.strip()

    class Config:
        schema_extra = {
            "example": {
                "source": "#set page(paper: \"a4\")\n#set text(font: \"New Computer Modern\")\n\n= John Doe\nSoftware Engineer",
                "format": "typst",
                "output_format": "pdf"
            }
        }


class CompileResponse(BaseModel):
    """Response model for successful compilation"""
    success: bool = Field(
        default=True, description="Compilation success status")
    output_url: Optional[str] = Field(
        None, description="URL to the compiled document")
    output_base64: Optional[str] = Field(
        None, description="Base64 encoded output (for small files)")
    compile_time: float = Field(..., description="Compilation time in seconds")
    warnings: list[str] = Field(
        default_factory=list, description="Compilation warnings")

    class Config:
        schema_extra = {
            "example": {
                "success": True,
                "output_url": "/output/abc123.pdf",
                "compile_time": 0.342,
                "warnings": []
            }
        }


class CompileError(BaseModel):
    """Response model for compilation errors"""
    success: bool = Field(default=False)
    error: str = Field(..., description="Error message")
    error_type: str = Field(...,
                            description="Type of error (syntax, timeout, etc.)")
    line_number: Optional[int] = Field(
        None, description="Line number where error occurred")
    details: Optional[str] = Field(
        None, description="Detailed error information")

    class Config:
        schema_extra = {
            "example": {
                "success": False,
                "error": "Syntax error in document",
                "error_type": "syntax_error",
                "line_number": 5,
                "details": "unexpected token at line 5"
            }
        }


# AI Generation Schemas
class GenerateRequest(BaseModel):
    """Request model for AI resume generation"""
    prompt: str = Field(..., description="User prompt for resume generation",
                        min_length=10, max_length=2000)
    format: DocumentFormat = Field(...,
                                   description="Desired output format (typst/latex)")
    template: Optional[str] = Field(
        None, description="Optional template name to use")
    include_skills: Optional[list[str]] = Field(
        None, description="Skills to highlight")
    include_experience: Optional[list[str]] = Field(
        None, description="Experience to include")
    style: Optional[str] = Field(
        "professional", description="Resume style (professional, modern, minimal)")

    @validator('prompt')
    def validate_prompt(cls, v):
        if len(v.strip()) < 10:
            raise ValueError("Prompt must be at least 10 characters")
        return v.strip()

    class Config:
        schema_extra = {
            "example": {
                "prompt": "Create a resume for a senior software engineer with 5 years experience in Python and React",
                "format": "typst",
                "style": "modern",
                "include_skills": ["Python", "React", "FastAPI", "PostgreSQL"]
            }
        }


class GenerateResponse(BaseModel):
    """Response model for AI generation"""
    success: bool = Field(default=True)
    source: str = Field(..., description="Generated Typst/LaTeX source code")
    format: DocumentFormat = Field(..., description="Format of generated code")
    preview_url: Optional[str] = Field(
        None, description="URL to compiled preview")
    generation_time: float = Field(...,
                                   description="Generation time in seconds")
    model_used: str = Field(..., description="AI model used for generation")

    class Config:
        schema_extra = {
            "example": {
                "success": True,
                "source": "#set page(paper: \"a4\")\n...",
                "format": "typst",
                "preview_url": "/output/preview_xyz.pdf",
                "generation_time": 1.23,
                "model_used": "llama-3.1-70b-versatile"
            }
        }


class GenerateError(BaseModel):
    """Response model for generation errors"""
    success: bool = Field(default=False)
    error: str = Field(..., description="Error message")
    error_type: str = Field(..., description="Type of error")

    class Config:
        schema_extra = {
            "example": {
                "success": False,
                "error": "AI service unavailable",
                "error_type": "service_error"
            }
        }


# Template Schemas
class Template(BaseModel):
    """Template model"""
    id: str = Field(..., description="Template unique identifier")
    name: str = Field(..., description="Template name")
    description: str = Field(..., description="Template description")
    format: DocumentFormat = Field(..., description="Template format")
    source: str = Field(..., description="Template source code")
    preview_url: Optional[str] = Field(None, description="Preview image URL")
    tags: list[str] = Field(default_factory=list, description="Template tags")
    created_at: datetime = Field(default_factory=datetime.now)

    class Config:
        schema_extra = {
            "example": {
                "id": "modern-software-engineer",
                "name": "Modern Software Engineer",
                "description": "Clean, modern template for software engineers",
                "format": "typst",
                "source": "#set page...",
                "tags": ["modern", "tech", "minimal"]
            }
        }


class TemplateListResponse(BaseModel):
    """Response model for template listing"""
    templates: list[Template] = Field(...,
                                      description="List of available templates")
    total: int = Field(..., description="Total number of templates")

    class Config:
        schema_extra = {
            "example": {
                "templates": [],
                "total": 5
            }
        }


# Health Check Schema
class HealthCheckResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Service status")
    timestamp: float = Field(..., description="Current timestamp")
    services: dict = Field(..., description="Status of individual services")

    class Config:
        schema_extra = {
            "example": {
                "status": "healthy",
                "timestamp": 1234567890.123,
                "services": {
                    "api": "operational",
                    "compiler": "operational",
                    "ai": "operational"
                }
            }
        }
