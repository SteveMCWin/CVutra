from fastapi import APIRouter, HTTPException, status
import logging
import time
import base64
import hashlib

from app.models.schemas import (
    OptimizeResumeRequest,
    OptimizeResumeResponse,
    OptimizeResumeError,
    DocumentFormat
)
from app.services.ai_service import get_optimizer, AIServiceError
from app.services.compiler import get_compiler, CompilerError

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/optimize-resume", response_model=OptimizeResumeResponse, responses={
    400: {"model": OptimizeResumeError},
    500: {"model": OptimizeResumeError}
})
async def optimize_resume(request: OptimizeResumeRequest):
    """
    Optimize a resume for a specific job posting or hackathon using AI
    
    This endpoint:
    1. Analyzes the job/hackathon posting
    2. Optimizes the resume to match requirements
    3. Compiles the optimized resume to PDF
    4. Returns both the source code and PDF preview
    
    **Important**: The AI will only modify existing content, never fabricate information.
    
    - **mode**: job or hackathon
    - **posting**: Job posting or hackathon description
    - **current_resume**: Your current resume in LaTeX or Typst
    - **additional_message**: Optional additional context about your experience
    """
    start_time = time.time()
    optimizer = get_optimizer()
    compiler = get_compiler()
    
    logger.info(f"Optimizing resume for {request.mode} ({len(request.current_resume)} chars)")
    
    try:
        # Step 1: Optimize the resume with AI
        optimized_resume, format_type = optimizer.optimize_resume(
            mode=request.mode.value,
            posting=request.posting,
            current_resume=request.current_resume,
            additional_message=request.additional_message
        )
        
        optimization_time = time.time() - start_time
        logger.info(f"Resume optimized in {optimization_time:.3f}s")
        
        # Step 2: Compile the optimized resume
        compile_start = time.time()
        try:
            output_bytes, warnings = compiler.compile(
                source=optimized_resume,
                format=format_type,
                output_format="pdf"
            )
            compilation_time = time.time() - compile_start
            logger.info(f"Optimized resume compiled in {compilation_time:.3f}s")
            
            # Generate changes summary
            changes_summary = optimizer.generate_changes_summary(
                request.current_resume,
                optimized_resume
            )
            
            # Return base64 for small files, URL for large files
            if len(output_bytes) < 1024 * 1024:  # 1MB
                preview_base64 = base64.b64encode(output_bytes).decode('utf-8')
                
                return OptimizeResumeResponse(
                    success=True,
                    optimized_resume=optimized_resume,
                    format=DocumentFormat(format_type),
                    preview_base64=preview_base64,
                    optimization_time=optimization_time,
                    compilation_time=compilation_time,
                    model_used=optimizer.model,
                    changes_summary=changes_summary
                )
            else:
                # Save large file and return URL
                file_hash = hashlib.sha256(optimized_resume.encode()).hexdigest()[:16]
                output_path = compiler.save_output(output_bytes, file_hash, "pdf")
                
                return OptimizeResumeResponse(
                    success=True,
                    optimized_resume=optimized_resume,
                    format=DocumentFormat(format_type),
                    preview_url=f"/api/compile/output/{file_hash}.pdf",
                    optimization_time=optimization_time,
                    compilation_time=compilation_time,
                    model_used=optimizer.model,
                    changes_summary=changes_summary
                )
        
        except CompilerError as e:
            # If compilation fails, still return the optimized source
            logger.warning(f"Compilation failed but optimization succeeded: {e.message}")
            
            return OptimizeResumeResponse(
                success=True,
                optimized_resume=optimized_resume,
                format=DocumentFormat(format_type),
                preview_base64=None,
                preview_url=None,
                optimization_time=optimization_time,
                compilation_time=None,
                model_used=optimizer.model,
                changes_summary="Resume optimized but compilation failed. Please check the output for syntax errors."
            )
    
    except AIServiceError as e:
        total_time = time.time() - start_time
        logger.error(f"AI optimization failed: {e.message}")
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error": e.message,
                "error_type": e.error_type,
                "details": str(e)
            }
        )
    
    except Exception as e:
        total_time = time.time() - start_time
        logger.error(f"Unexpected error during optimization: {e}", exc_info=True)
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error": "Internal server error during optimization",
                "error_type": "internal_error",
                "details": str(e)
            }
        )


@router.get("/health")
async def ai_health():
    """
    Check if AI service is available
    """
    try:
        optimizer = get_optimizer()
        
        return {
            "status": "healthy",
            "service": "groq",
            "model": optimizer.model,
            "api_key_configured": bool(optimizer.api_key)
        }
    except AIServiceError as e:
        return {
            "status": "unhealthy",
            "error": e.message,
            "error_type": e.error_type
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "error_type": "unknown"
        }


@router.get("/models")
async def list_available_models():
    """
    List available AI models for optimization
    """
    return {
        "models": [
            {
                "id": "llama-3.1-70b-versatile",
                "name": "Llama 3.1 70B",
                "description": "Best quality, slower",
                "recommended": True
            },
            {
                "id": "llama-3.1-8b-instant",
                "name": "Llama 3.1 8B",
                "description": "Faster, good quality",
                "recommended": False
            },
            {
                "id": "mixtral-8x7b-32768",
                "name": "Mixtral 8x7B",
                "description": "Alternative model, large context",
                "recommended": False
            }
        ],
        "current": get_optimizer().model
    }
