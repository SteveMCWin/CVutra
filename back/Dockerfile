FROM python:3.13.7-slim

# Install system dependencies for Typst and LaTeX
RUN apt-get update && apt-get install -y \
    # LaTeX (lightweight version)
    texlive-latex-base \
    texlive-latex-extra \
    texlive-fonts-recommended \
    texlive-fonts-extra \
    # Typst dependencies
    curl \
    wget \
    xz-utils \ 
    # For PDF manipulation
    poppler-utils \
    # Cleanup
    && rm -rf /var/lib/apt/lists/*

# Install Typst
RUN curl -fsSL https://github.com/typst/typst/releases/download/v0.11.1/typst-x86_64-unknown-linux-musl.tar.xz \
    -o typst.tar.xz \
    && tar -xf typst.tar.xz \
    && mv typst-x86_64-unknown-linux-musl/typst /usr/local/bin/ \
    && rm -rf typst.tar.xz typst-x86_64-unknown-linux-musl \
    && chmod +x /usr/local/bin/typst

# Set working directory
WORKDIR /code

# Copy requirements and install Python dependencies
COPY ./requirements.txt /code/requirements.txt
RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

# Copy application code
COPY ./app /code/app
COPY ./main.py /code/main.py

# Create directories for temporary files and output
RUN mkdir -p /code/temp /code/output && \
    chmod 755 /code/temp /code/output

# Create non-root user for security
RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /code

# Switch to non-root user
USER appuser

# Expose port
EXPOSE 8000

# Health check - fix the URL path
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# Run the application - FIXED: added --reload for development
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]