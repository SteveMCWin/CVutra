#!/usr/bin/env python3
"""
Test script for AI resume optimization

Usage:
    python test_ai_optimize.py -r resume.tex -j job_posting.txt
    python test_ai_optimize.py -r resume.typ -j job.txt -m "I have Python experience"
"""

import argparse
import requests
import base64
import sys
from pathlib import Path


def optimize_resume(
    resume_file: str,
    posting_file: str,
    mode: str = "job",
    additional_message: str = None,
    api_url: str = "http://localhost:8000"
):
    """
    Send optimization request to the API
    """
    # Read files
    resume_path = Path(resume_file)
    posting_path = Path(posting_file)

    if not resume_path.exists():
        print(f"❌ Error: Resume file '{resume_file}' not found")
        sys.exit(1)

    if not posting_path.exists():
        print(f"❌ Error: Posting file '{posting_file}' not found")
        sys.exit(1)

    try:
        resume_content = resume_path.read_text(encoding='utf-8')
        posting_content = posting_path.read_text(encoding='utf-8')
    except Exception as e:
        print(f"❌ Error reading files: {e}")
        sys.exit(1)

    print(f"📄 Resume: {resume_file} ({len(resume_content)} chars)")
    print(f"📋 Posting: {posting_file} ({len(posting_content)} chars)")
    print(f"🎯 Mode: {mode}")
    if additional_message:
        print(f"💬 Message: {additional_message}")
    print(f"\n🤖 Sending to AI for optimization...")
    print(f"⏳ This may take 5-15 seconds...\n")

    # Prepare request
    endpoint = f"{api_url}/api/ai/optimize-resume"
    json_data = {
        "mode": mode,
        "posting": posting_content,
        "current_resume": resume_content,
        "additional_message": additional_message
    }

    try:
        response = requests.post(endpoint, json=json_data, timeout=120)
        response.raise_for_status()
    except requests.exceptions.ConnectionError:
        print(f"❌ Error: Could not connect to API at {api_url}")
        print("   Make sure the server is running and GROQ_API_KEY is set!")
        sys.exit(1)
    except requests.exceptions.Timeout:
        print(f"❌ Error: Request timed out after 120 seconds")
        sys.exit(1)
    except requests.exceptions.HTTPError as e:
        print(f"❌ HTTP Error: {e}")
        try:
            error_detail = response.json()
            print(f"\n📋 Error details:")
            print(f"   {error_detail.get('detail', {})}")
        except:
            print(response.text)
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)

    # Parse response
    try:
        data = response.json()
    except Exception as e:
        print(f"❌ Error parsing response: {e}")
        sys.exit(1)

    if not data.get('success', False):
        print(f"❌ Optimization failed!")
        print(f"   Error: {data.get('error', 'Unknown error')}")
        sys.exit(1)

    # Success!
    opt_time = data.get('optimization_time', 0)
    comp_time = data.get('compilation_time', 0)
    model = data.get('model_used', 'unknown')
    changes = data.get('changes_summary', 'No summary available')

    print(f"✅ Optimization successful!")
    print(f"   ⏱️  AI optimization: {opt_time:.2f}s")
    if comp_time:
        print(f"   ⏱️  Compilation: {comp_time:.2f}s")
    print(f"   🤖 Model: {model}")
    print(f"   📝 Format: {data.get('format', 'unknown')}")
    print(f"\n📊 Changes summary:")
    print(f"   {changes}")

    # Save optimized resume
    resume_format = data.get('format', 'latex')
    extension = 'tex' if resume_format == 'latex' else 'typ'
    optimized_file = resume_path.stem + f"_optimized.{extension}"

    try:
        with open(optimized_file, 'w', encoding='utf-8') as f:
            f.write(data['optimized_resume'])
        print(f"\n💾 Optimized resume saved: {optimized_file}")
        print(f"   Size: {len(data['optimized_resume'])} characters")
    except Exception as e:
        print(f"❌ Error saving optimized resume: {e}")
        sys.exit(1)

    # Save PDF if available
    if data.get('preview_base64'):
        pdf_file = resume_path.stem + "_optimized.pdf"
        try:
            pdf_bytes = base64.b64decode(data['preview_base64'])
            with open(pdf_file, 'wb') as f:
                f.write(pdf_bytes)
            print(f"💾 Preview PDF saved: {pdf_file}")
            print(f"   Size: {len(pdf_bytes)} bytes")
        except Exception as e:
            print(f"⚠️  Warning: Could not save PDF: {e}")
    elif data.get('preview_url'):
        print(f"🔗 Preview available at: {api_url}{data['preview_url']}")
    else:
        print(f"⚠️  No preview generated (compilation may have failed)")

    print(f"\n🎉 Done! Review the optimized resume and make any final adjustments.")


def main():
    parser = argparse.ArgumentParser(
        description='Test AI resume optimization',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python test_ai_optimize.py -r resume.tex -j job_posting.txt
  python test_ai_optimize.py -r resume.typ -j hackathon.txt --mode hackathon
  python test_ai_optimize.py -r resume.tex -j job.txt -m "I have Python experience from hackathons"
        """
    )

    parser.add_argument(
        '-r', '--resume',
        required=True,
        help='Path to resume file (LaTeX or Typst)'
    )

    parser.add_argument(
        '-j', '--job-posting',
        required=True,
        help='Path to job posting or hackathon description file'
    )

    parser.add_argument(
        '--mode',
        choices=['job', 'hackathon'],
        default='job',
        help='Optimization mode (default: job)'
    )

    parser.add_argument(
        '-m', '--message',
        help='Additional message/context for the AI'
    )

    parser.add_argument(
        '--url',
        default='http://localhost:8000',
        help='API base URL (default: http://localhost:8000)'
    )

    args = parser.parse_args()

    optimize_resume(
        resume_file=args.resume,
        posting_file=args.job_posting,
        mode=args.mode,
        additional_message=args.message,
        api_url=args.url
    )


if __name__ == "__main__":
    main()
