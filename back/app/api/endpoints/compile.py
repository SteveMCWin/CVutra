from fastapi import APIRouter, HTTPException, status
from fastapi.responses import Response, FileResponse
import logging
import time
import base64
import hashlib
from pathlib import Path

from app.models.schemas import (
    CompileRequest,
    CompileResponse,
    CompileError as CompileErrorSchema,
    OutputFormat
)
from app.services.compiler import get_compiler, CompilerError

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/", response_model=CompileResponse, responses={
    400: {"model": CompileErrorSchema},
    500: {"model": CompileErrorSchema}
})
async def compile_document(request: CompileRequest):
    """
    Compile Typst or LaTeX document to PDF or PNG

    - **source**: Document source code (Typst or LaTeX)
    - **format**: Source format (typst or latex)
    - **output_format**: Desired output format (pdf or png)

    Returns the compiled document as base64 or a URL to the output file.
    """
    start_time = time.time()
    compiler = get_compiler()

    try:
        logger.info(f"Compiling {request.format} document ({
                    len(request.source)} chars)")

        # Compile the document
        output_bytes, warnings = compiler.compile(
            source=request.source,
            format=request.format.value,
            output_format=request.output_format.value
        )

        # For small files (< 1MB), return base64 directly
        # For larger files, save to disk and return URL
        if len(output_bytes) < 1024 * 1024:  # 1MB
            output_base64 = base64.b64encode(output_bytes).decode('utf-8')
            compile_time = time.time() - start_time

            logger.info(f"Compilation successful in {
                        compile_time:.3f}s (base64)")
            return CompileResponse(
                success=True,
                output_base64=output_base64,
                compile_time=compile_time,
                warnings=warnings
            )
        else:
            # Save to disk and return URL
            file_hash = hashlib.sha256(
                request.source.encode()).hexdigest()[:16]
            output_path = compiler.save_output(
                output_bytes,
                file_hash,
                request.output_format.value
            )
            compile_time = time.time() - start_time

            logger.info(f"Compilation successful in {
                        compile_time:.3f}s (file)")
            return CompileResponse(
                success=True,
                output_url=f"/api/compile/output/{
                    file_hash}.{request.output_format.value}",
                compile_time=compile_time,
                warnings=warnings
            )

    except CompilerError as e:
        compile_time = time.time() - start_time
        logger.error(f"Compilation failed: {e.message}")

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": e.message,
                "error_type": e.error_type,
                "line_number": e.line_number,
                "details": str(e)
            }
        )

    except Exception as e:
        compile_time = time.time() - start_time
        logger.error(f"Unexpected error during compilation: {
                     e}", exc_info=True)

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error": "Internal server error during compilation",
                "error_type": "internal_error",
                "details": str(e)
            }
        )


@router.post("/typst", response_model=CompileResponse, responses={
    400: {"model": CompileErrorSchema},
    500: {"model": CompileErrorSchema}
})
async def compile_typst(request: CompileRequest):
    """
    Convenience endpoint for compiling Typst documents

    Accepts a JSON body with:
    - **source**: Typst source code
    - **format**: Must be "typst"
    - **output_format**: Desired output format (pdf or png)
    """
    if request.format.value != "typst":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This endpoint only accepts Typst format"
        )
    return await compile_document(request)


@router.post("/latex", response_model=CompileResponse, responses={
    400: {"model": CompileErrorSchema},
    500: {"model": CompileErrorSchema}
})
async def compile_latex(request: CompileRequest):
    """
    Convenience endpoint for compiling LaTeX documents

    Accepts a JSON body with:
    - **source**: LaTeX source code
    - **format**: Must be "latex"
    - **output_format**: Must be "pdf" (LaTeX only supports PDF)

    Note: LaTeX only supports PDF output
    """
    if request.format.value != "latex":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This endpoint only accepts LaTeX format"
        )
    if request.output_format != OutputFormat.PDF:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="LaTeX only supports PDF output"
        )
    return await compile_document(request)


@router.get("/output/{filename}")
async def get_output_file(filename: str):
    """
    Retrieve a compiled output file

    - **filename**: Name of the output file (e.g., abc123.pdf)
    """
    compiler = get_compiler()
    file_path = compiler.output_dir / filename

    if not file_path.exists():
        logger.warning(f"Output file not found: {filename}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Output file not found"
        )

    # Security check: ensure the file is within output directory
    try:
        file_path.resolve().relative_to(compiler.output_dir.resolve())
    except ValueError:
        logger.error(f"Path traversal attempt: {filename}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    # Determine media type
    media_type = "application/pdf" if filename.endswith(
        ".pdf") else "image/png"

    return FileResponse(
        path=file_path,
        media_type=media_type,
        filename=filename
    )


@router.delete("/output/{filename}")
async def delete_output_file(filename: str):
    """
    Delete a compiled output file

    - **filename**: Name of the output file to delete
    """
    compiler = get_compiler()
    file_path = compiler.output_dir / filename

    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Output file not found"
        )

    # Security check
    try:
        file_path.resolve().relative_to(compiler.output_dir.resolve())
    except ValueError:
        logger.error(f"Path traversal attempt: {filename}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    try:
        file_path.unlink()
        logger.info(f"Deleted output file: {filename}")
        return {"success": True, "message": f"File {filename} deleted"}
    except Exception as e:
        logger.error(f"Failed to delete file {filename}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete file"
        )


@router.get("/health")
async def compiler_health():
    """
    Check if compiler services are available
    """
    compiler = get_compiler()

    # Test Typst
    typst_available = False
    try:
        import subprocess
        result = subprocess.run(
            ["typst", "--version"],
            capture_output=True,
            timeout=5
        )
        typst_available = result.returncode == 0
    except:
        pass

    # Test LaTeX
    latex_available = False
    try:
        import subprocess
        result = subprocess.run(
            ["pdflatex", "--version"],
            capture_output=True,
            timeout=5
        )
        latex_available = result.returncode == 0
    except:
        pass

    return {
        "status": "healthy" if (typst_available and latex_available) else "degraded",
        "compilers": {
            "typst": "available" if typst_available else "unavailable",
            "latex": "available" if latex_available else "unavailable"
        },
        "temp_dir": str(compiler.temp_dir),
        "output_dir": str(compiler.output_dir)
    }
