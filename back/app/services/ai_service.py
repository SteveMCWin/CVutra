import os
import logging
from typing import Tuple, Optional
from groq import Groq

logger = logging.getLogger(__name__)


class AIServiceError(Exception):
    """Custom exception for AI service errors"""
    def __init__(self, message: str, error_type: str = "ai_error"):
        self.message = message
        self.error_type = error_type
        super().__init__(self.message)


class AIResumeOptimizer:
    """Service for optimizing resumes using Groq AI"""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "llama-3.1-70b-versatile"):
        """
        Initialize the AI optimizer
        
        Args:
            api_key: Groq API key (defaults to GROQ_API_KEY env var)
            model: Model to use for optimization
        """
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise AIServiceError(
                "GROQ_API_KEY not found in environment variables",
                "configuration_error"
            )
        
        self.model = model
        self.client = Groq(api_key=self.api_key)
        logger.info(f"AI Optimizer initialized with model: {model}")
    
    def _detect_format(self, resume: str) -> str:
        """
        Auto-detect if resume is LaTeX or Typst
        
        Args:
            resume: Resume source code
            
        Returns:
            "latex" or "typst"
        """
        # LaTeX indicators
        if "\\documentclass" in resume or "\\begin{document}" in resume:
            return "latex"
        
        # Typst indicators (uses # for headings, = for sections)
        if resume.strip().startswith("#") or "\n#" in resume or "\n=" in resume:
            return "typst"
        
        # Default to LaTeX if unclear
        logger.warning("Could not definitively detect format, defaulting to LaTeX")
        return "latex"
    
    def _build_system_prompt(self, format_type: str, mode: str) -> str:
        """
        Build the system prompt for the AI
        
        Args:
            format_type: "latex" or "typst"
            mode: "job" or "hackathon"
        """
        format_instructions = {
            "latex": """You are an expert at LaTeX resume formatting. You understand LaTeX syntax perfectly and can modify LaTeX documents while preserving their structure and formatting commands.""",
            "typst": """You are an expert at Typst document formatting. You understand Typst syntax perfectly and can modify Typst documents while preserving their structure and formatting."""
        }
        
        mode_context = {
            "job": "a job application",
            "hackathon": "a hackathon application"
        }
        
        return f"""{format_instructions[format_type]}

Your task is to optimize a resume for {mode_context[mode]}. You must follow these CRITICAL rules:

1. **NEVER fabricate information**: Do not add fake work experience, projects, skills, dates, or achievements
2. **Only modify existing content**: You can reword, reorder, and emphasize existing information
3. **Preserve the format**: Keep all {format_type.upper()} commands and structure intact
4. **Match keywords**: Align the resume's language with keywords from the posting
5. **Highlight relevance**: Reorder sections/items to emphasize the most relevant experience
6. **Improve descriptions**: Make bullet points more impactful and achievement-focused
7. **Maintain authenticity**: All information must remain truthful to the original resume

Optimization strategies you CAN use:
- Reword bullet points to match job requirements terminology
- Reorder experience/projects to put most relevant first
- Emphasize skills that match the posting
- Make descriptions more concise and impactful
- Add minor formatting improvements for readability

Optimization strategies you CANNOT use:
- Adding new work experience or projects that don't exist
- Adding skills the person doesn't have
- Changing dates or durations
- Inventing achievements or metrics
- Adding fake certifications or education

Return ONLY the optimized {format_type.upper()} code, with no explanations, markdown formatting, or additional text."""
    
    def _build_user_prompt(self, mode: str, posting: str, resume: str, additional_message: Optional[str]) -> str:
        """
        Build the user prompt with all context
        
        Args:
            mode: "job" or "hackathon"
            posting: Job/hackathon details
            resume: Current resume
            additional_message: Additional user instructions
        """
        context = "job posting" if mode == "job" else "hackathon description"
        
        prompt = f"""Here is the {context}:

{posting}

---

Here is my current resume:

{resume}"""
        
        if additional_message:
            prompt += f"""

---

Additional context about my experience:
{additional_message}"""
        
        prompt += f"""

---

Please optimize my resume for this {context}. Remember:
- Only modify and improve what's already there
- Do not fabricate any information
- Return ONLY the optimized resume code, nothing else"""
        
        return prompt
    
    def optimize_resume(
        self,
        mode: str,
        posting: str,
        current_resume: str,
        additional_message: Optional[str] = None
    ) -> Tuple[str, str]:
        """
        Optimize a resume using AI
        
        Args:
            mode: "job" or "hackathon"
            posting: Job posting or hackathon details
            current_resume: Current resume source code
            additional_message: Optional additional instructions
            
        Returns:
            Tuple of (optimized_resume, format_type)
            
        Raises:
            AIServiceError: If optimization fails
        """
        # Detect format
        format_type = self._detect_format(current_resume)
        logger.info(f"Detected resume format: {format_type}")
        
        # Build prompts
        system_prompt = self._build_system_prompt(format_type, mode)
        user_prompt = self._build_user_prompt(mode, posting, current_resume, additional_message)
        
        try:
            logger.info(f"Sending optimization request to Groq ({self.model})")
            
            # Call Groq API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,  # Lower temperature for more consistent output
                max_tokens=8000,  # Allow for full resume output
                top_p=0.9
            )
            
            optimized_resume = response.choices[0].message.content.strip()
            
            # Clean up any markdown code blocks that might have been added
            if optimized_resume.startswith("```"):
                # Remove opening code block
                lines = optimized_resume.split('\n')
                if lines[0].startswith("```"):
                    lines = lines[1:]
                if lines[-1].strip() == "```":
                    lines = lines[:-1]
                optimized_resume = '\n'.join(lines).strip()
            
            logger.info(f"Optimization complete: {len(optimized_resume)} characters")
            
            return optimized_resume, format_type
            
        except Exception as e:
            logger.error(f"Groq API error: {e}")
            raise AIServiceError(
                f"Failed to optimize resume: {str(e)}",
                "api_error"
            )
    
    def generate_changes_summary(
        self,
        original: str,
        optimized: str
    ) -> str:
        """
        Generate a brief summary of what changed (optional enhancement)
        
        Args:
            original: Original resume
            optimized: Optimized resume
            
        Returns:
            Summary string
        """
        # Simple heuristic-based summary
        orig_lines = len(original.split('\n'))
        opt_lines = len(optimized.split('\n'))
        
        if orig_lines == opt_lines:
            return "Content reworded and reordered for better alignment with the posting"
        elif opt_lines > orig_lines:
            return "Content expanded and reorganized with improved formatting"
        else:
            return "Content condensed and refined for clarity and relevance"


# Singleton instance
_optimizer_instance: Optional[AIResumeOptimizer] = None


def get_optimizer() -> AIResumeOptimizer:
    """Get or create optimizer singleton instance"""
    global _optimizer_instance
    if _optimizer_instance is None:
        _optimizer_instance = AIResumeOptimizer()
    return _optimizer_instance
