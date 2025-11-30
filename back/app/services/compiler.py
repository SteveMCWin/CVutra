import subprocess
import tempfile
import os
import shutil
import hashlib
import base64
from pathlib import Path
from typing import Tuple, Optional
import logging
from enum import Enum

logger = logging.getLogger(__name__)


class CompilerError(Exception):
    """Custom exception for compilation errors"""

    def __init__(self, message: str, error_type: str = "compilation_error", line_number: Optional[int] = None):
        self.message = message
        self.error_type = error_type
        self.line_number = line_number
        super().__init__(self.message)


class CompilerType(str, Enum):
    TYPST = "typst"
    LATEX = "latex"


class DocumentCompiler:
    """Service for compiling Typst and LaTeX documents"""

    def __init__(self,
                 temp_dir: str = "/tmp/resume_compiler",
                 output_dir: str = "/tmp/resume_output",
                 timeout: int = 30,
                 max_file_size: int = 10 * 1024 * 1024):  # 10MB
        """
        Initialize the compiler service

        Args:
            temp_dir: Directory for temporary compilation files
            output_dir: Directory for output files
            timeout: Maximum compilation time in seconds
            max_file_size: Maximum output file size in bytes
        """
        self.temp_dir = Path(temp_dir)
        self.output_dir = Path(output_dir)
        self.timeout = timeout
        self.max_file_size = max_file_size

        # Create directories if they don't exist
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        logger.info(f"Compiler initialized: temp={
                    temp_dir}, output={output_dir}")

    def _generate_file_hash(self, content: str) -> str:
        """Generate SHA256 hash of content for caching"""
        return hashlib.sha256(content.encode()).hexdigest()[:16]

    def _parse_typst_error(self, stderr: str) -> Tuple[str, Optional[int]]:
        """Parse Typst error messages to extract line numbers"""
        lines = stderr.split('\n')
        error_msg = stderr
        line_number = None

        for line in lines:
            if 'error:' in line.lower():
                error_msg = line
            # Typst errors often show "at line X"
            if ':' in line and 'line' in line.lower():
                try:
                    parts = line.split(':')
                    for part in parts:
                        if part.strip().isdigit():
                            line_number = int(part.strip())
                            break
                except:
                    pass

        return error_msg, line_number

    def _parse_latex_error(self, stderr: str) -> Tuple[str, Optional[int]]:
        """Parse LaTeX error messages to extract line numbers"""
        lines = stderr.split('\n')
        error_msg = "LaTeX compilation failed"
        line_number = None

        for line in lines:
            if line.startswith('!'):
                error_msg = line[1:].strip()
            if line.startswith('l.'):
                try:
                    line_number = int(line[2:].split()[0])
                except:
                    pass

        return error_msg, line_number

    def compile_typst(self, source: str, output_format: str = "pdf") -> Tuple[bytes, list[str]]:
        """
        Compile Typst source code to PDF or PNG

        Args:
            source: Typst source code
            output_format: Output format (pdf or png)

        Returns:
            Tuple of (compiled_bytes, warnings)

        Raises:
            CompilerError: If compilation fails
        """
        file_hash = self._generate_file_hash(source)
        temp_file = self.temp_dir / f"{file_hash}.typ"
        output_file = self.output_dir / f"{file_hash}.{output_format}"

        try:
            # Write source to temporary file
            temp_file.write_text(source, encoding='utf-8')
            logger.info(f"Compiling Typst file: {temp_file}")

            # Prepare compilation command
            cmd = [
                "typst", "compile",
                str(temp_file),
                str(output_file)
            ]

            if output_format == "png":
                cmd.extend(["--format", "png"])

            # Run compilation with timeout
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                cwd=str(self.temp_dir)
            )

            # Check for compilation errors
            if result.returncode != 0:
                error_msg, line_number = self._parse_typst_error(result.stderr)
                logger.error(f"Typst compilation failed: {error_msg}")
                raise CompilerError(
                    message=error_msg or "Typst compilation failed",
                    error_type="typst_error",
                    line_number=line_number
                )

            # Check if output file exists and is within size limits
            if not output_file.exists():
                raise CompilerError(
                    "Output file was not generated", "output_error")

            file_size = output_file.stat().st_size
            if file_size > self.max_file_size:
                raise CompilerError(
                    f"Output file too large: {file_size} bytes",
                    "size_error"
                )

            # Read output file
            output_bytes = output_file.read_bytes()

            # Parse warnings from stderr
            warnings = [line for line in result.stderr.split('\n')
                        if line.strip() and 'warning' in line.lower()]

            logger.info(f"Typst compilation successful: {
                        len(output_bytes)} bytes")
            return output_bytes, warnings

        except subprocess.TimeoutExpired:
            logger.error(f"Typst compilation timeout after {self.timeout}s")
            raise CompilerError(
                f"Compilation timeout after {self.timeout} seconds",
                "timeout_error"
            )
        except CompilerError:
            raise
        except Exception as e:
            logger.error(f"Unexpected error during Typst compilation: {e}")
            raise CompilerError(str(e), "unknown_error")
        finally:
            # Cleanup temporary files
            if temp_file.exists():
                temp_file.unlink()

    def compile_latex(self, source: str, output_format: str = "pdf") -> Tuple[bytes, list[str]]:
        """
        Compile LaTeX source code to PDF

        Args:
            source: LaTeX source code
            output_format: Output format (currently only pdf supported)

        Returns:
            Tuple of (compiled_bytes, warnings)

        Raises:
            CompilerError: If compilation fails
        """
        if output_format != "pdf":
            raise CompilerError(
                "LaTeX only supports PDF output", "unsupported_format")

        file_hash = self._generate_file_hash(source)

        # Create a temporary directory for this compilation
        # (LaTeX generates many auxiliary files)
        compile_dir = self.temp_dir / file_hash
        compile_dir.mkdir(exist_ok=True)

        temp_file = compile_dir / "document.tex"
        output_file = compile_dir / "document.pdf"
        final_output = self.output_dir / f"{file_hash}.pdf"

        try:
            # Write source to temporary file
            temp_file.write_text(source, encoding='utf-8')
            logger.info(f"Compiling LaTeX file: {temp_file}")

            # Run pdflatex (may need to run twice for references)
            cmd = [
                "pdflatex",
                "-interaction=nonstopmode",
                "-output-directory", str(compile_dir),
                str(temp_file)
            ]

            # First pass
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                cwd=str(compile_dir)
            )

            # Check for compilation errors
            if result.returncode != 0 or not output_file.exists():
                error_msg, line_number = self._parse_latex_error(
                    result.stdout + result.stderr)
                logger.error(f"LaTeX compilation failed: {error_msg}")
                raise CompilerError(
                    message=error_msg,
                    error_type="latex_error",
                    line_number=line_number
                )

            # Check file size
            file_size = output_file.stat().st_size
            if file_size > self.max_file_size:
                raise CompilerError(
                    f"Output file too large: {file_size} bytes",
                    "size_error"
                )

            # Move output to final location
            shutil.copy(output_file, final_output)
            output_bytes = final_output.read_bytes()

            # Parse warnings
            warnings = [line for line in result.stdout.split('\n')
                        if 'warning' in line.lower()]

            logger.info(f"LaTeX compilation successful: {
                        len(output_bytes)} bytes")
            return output_bytes, warnings

        except subprocess.TimeoutExpired:
            logger.error(f"LaTeX compilation timeout after {self.timeout}s")
            raise CompilerError(
                f"Compilation timeout after {self.timeout} seconds",
                "timeout_error"
            )
        except CompilerError:
            raise
        except Exception as e:
            logger.error(f"Unexpected error during LaTeX compilation: {e}")
            raise CompilerError(str(e), "unknown_error")
        finally:
            # Cleanup temporary directory
            if compile_dir.exists():
                shutil.rmtree(compile_dir, ignore_errors=True)

    def compile(self, source: str, format: str, output_format: str = "pdf") -> Tuple[bytes, list[str]]:
        """
        Compile source code based on format

        Args:
            source: Source code
            format: Source format (typst or latex)
            output_format: Desired output format

        Returns:
            Tuple of (compiled_bytes, warnings)
        """
        if format.lower() == "typst":
            return self.compile_typst(source, output_format)
        elif format.lower() == "latex":
            return self.compile_latex(source, output_format)
        else:
            raise CompilerError(f"Unsupported format: {
                                format}", "unsupported_format")

    def compile_to_base64(self, source: str, format: str, output_format: str = "pdf") -> Tuple[str, list[str]]:
        """
        Compile and return base64 encoded output

        Returns:
            Tuple of (base64_string, warnings)
        """
        output_bytes, warnings = self.compile(source, format, output_format)
        base64_output = base64.b64encode(output_bytes).decode('utf-8')
        return base64_output, warnings

    def save_output(self, output_bytes: bytes, file_hash: str, format: str = "pdf") -> str:
        """
        Save compiled output to disk and return the file path

        Returns:
            Relative path to the saved file
        """
        output_file = self.output_dir / f"{file_hash}.{format}"
        output_file.write_bytes(output_bytes)
        return str(output_file.relative_to(self.output_dir.parent))


# Singleton instance
_compiler_instance: Optional[DocumentCompiler] = None


def get_compiler() -> DocumentCompiler:
    """Get or create compiler singleton instance"""
    global _compiler_instance
    if _compiler_instance is None:
        _compiler_instance = DocumentCompiler()
    return _compiler_instance
