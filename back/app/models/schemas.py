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
        json_schema_extra = {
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
        json_schema_extra = {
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
        json_schema_extra = {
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
        json_schema_extra = {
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
        json_schema_extra = {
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
        json_schema_extra = {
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
        json_schema_extra = {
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
        json_schema_extra = {
            "example": {
                "templates": [],
                "total": 5
            }
        }


# AI Resume Optimization Schemas
class OptimizationMode(str, Enum):
    """Mode for resume optimization"""
    JOB = "job"
    HACKATHON = "hackathon"


class OptimizeResumeRequest(BaseModel):
    """Request model for AI resume optimization"""
    mode: OptimizationMode = Field(...,
                                   description="Optimization mode (job or hackathon)")
    posting: str = Field(..., description="Job posting or hackathon details",
                         min_length=50, max_length=10000)
    current_resume: str = Field(..., description="Current resume in LaTeX or Typst format",
                                min_length=100, max_length=50000)
    additional_message: Optional[str] = Field(
        None, description="Additional instructions for the AI", max_length=2000)

    @validator('posting')
    def validate_posting(cls, v):
        if len(v.strip()) < 50:
            raise ValueError("Posting must be at least 50 characters")
        return v.strip()

    @validator('current_resume')
    def validate_resume(cls, v):
        if len(v.strip()) < 100:
            raise ValueError("Resume must be at least 100 characters")
        return v.strip()

    class Config:
        json_schema_extra = {
            "example": {
                "mode": "job",
                "posting": "We are looking for a DevOps Engineer with experience in Kubernetes, Docker, and CI/CD pipelines...",
                "current_resume": "\\documentclass[letterpaper,11pt]{article}...",
                "additional_message": "I have some Python experience from hackathons"
            }
        }


class OptimizeResumeResponse(BaseModel):
    """Response model for resume optimization"""
    success: bool = Field(default=True)
    optimized_resume: str = Field(...,
                                  description="Optimized resume source code")
    format: DocumentFormat = Field(...,
                                   description="Detected format of the resume")
    preview_url: Optional[str] = Field(
        None, description="URL to compiled preview PDF")
    preview_base64: Optional[str] = Field(
        None, description="Base64 encoded preview PDF")
    optimization_time: float = Field(...,
                                     description="Time taken for optimization in seconds")
    compilation_time: Optional[float] = Field(
        None, description="Time taken for compilation in seconds")
    model_used: str = Field(..., description="AI model used for optimization")
    changes_summary: Optional[str] = Field(
        None, description="Brief summary of changes made")

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "optimized_resume": "\\documentclass[letterpaper,11pt]{article}...",
                "format": "latex",
                "preview_base64": "JVBERi0xLjQK...",
                "optimization_time": 3.45,
                "compilation_time": 0.52,
                "model_used": "llama-3.1-70b-versatile",
                "changes_summary": "Emphasized DevOps and containerization experience, reordered projects to highlight relevant skills"
            }
        }


class OptimizeResumeError(BaseModel):
    """Response model for optimization errors"""
    success: bool = Field(default=False)
    error: str = Field(..., description="Error message")
    error_type: str = Field(..., description="Type of error")
    details: Optional[str] = Field(
        None, description="Detailed error information")

    class Config:
        json_schema_extra = {
            "example": {
                "success": False,
                "error": "AI service unavailable",
                "error_type": "service_error",
                "details": "Failed to connect to Groq API"
            }
        }


# Health Check Schema
class HealthCheckResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Service status")
    timestamp: float = Field(..., description="Current timestamp")
    services: dict = Field(..., description="Status of individual services")

    class Config:
        json_schema_extra = {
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
