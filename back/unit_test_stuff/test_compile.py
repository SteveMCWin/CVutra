#!/usr/bin/env python3
"""
CLI script to test Typst/LaTeX compilation via the Resume Builder API

Usage:
    python test_compile.py -f resume.typ -t pdf
    python test_compile.py -f resume.tex -t pdf
    python test_compile.py -f document.typ -t png
"""

import argparse
import requests
import base64
import sys
from pathlib import Path


def compile_document(filename: str, output_type: str, api_url: str = "http://localhost:8000"):
    """
    Send a compilation request to the API

    Args:
        filename: Path to the Typst/LaTeX file
        output_type: Output format (pdf or png)
        api_url: Base URL of the API
    """
    # Read the source file
    file_path = Path(filename)

    if not file_path.exists():
        print(f"❌ Error: File '{filename}' not found")
        sys.exit(1)

    try:
        source_code = file_path.read_text(encoding='utf-8')
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        sys.exit(1)

    # Determine format based on file extension
    extension = file_path.suffix.lower()
    if extension in ['.typ', '.typst']:
        format_type = 'typst'
    elif extension in ['.tex', '.latex']:
        format_type = 'latex'
    else:
        print(f"❌ Error: Unsupported file extension '{extension}'")
        print("   Supported: .typ, .typst, .tex, .latex")
        sys.exit(1)

    print(f"📄 Reading file: {filename}")
    print(f"📝 Format: {format_type}")
    print(f"🎯 Output: {output_type}")
    print(f"📊 Size: {len(source_code)} characters")
    print(f"\n🔄 Sending compilation request...")

    # Prepare the request
    endpoint = f"{api_url}/api/compile/{format_type}"
    json_data = {
        "source": source_code,
        "format": format_type,
        "output_format": output_type
    }

    try:
        response = requests.post(endpoint, json=json_data, timeout=60)
        response.raise_for_status()
    except requests.exceptions.ConnectionError:
        print(f"\n❌ Error: Could not connect to API at {api_url}")
        print("   Make sure the server is running!")
        sys.exit(1)
    except requests.exceptions.Timeout:
        print(f"\n❌ Error: Request timed out after 60 seconds")
        sys.exit(1)
    except requests.exceptions.HTTPError as e:
        print(f"\n❌ HTTP Error: {e}")
        try:
            error_detail = response.json()
            print(f"\n📋 Error details:")
            print(f"   Type: {error_detail.get(
                'detail', {}).get('error_type', 'unknown')}")
            print(f"   Message: {error_detail.get(
                'detail', {}).get('error', 'No message')}")
            if error_detail.get('detail', {}).get('line_number'):
                print(f"   Line: {error_detail['detail']['line_number']}")
        except:
            print(response.text)
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)

    # Parse response
    try:
        data = response.json()
    except Exception as e:
        print(f"\n❌ Error parsing response: {e}")
        sys.exit(1)

    if not data.get('success', False):
        print(f"\n❌ Compilation failed!")
        print(f"   Error: {data.get('error', 'Unknown error')}")
        sys.exit(1)

    # Success!
    compile_time = data.get('compile_time', 0)
    print(f"\n✅ Compilation successful! ({compile_time:.3f}s)")

    # Handle warnings
    warnings = data.get('warnings', [])
    if warnings:
        print(f"\n⚠️  Warnings ({len(warnings)}):")
        for warning in warnings:
            print(f"   • {warning}")

    # Save output
    output_filename = file_path.stem + f"_output.{output_type}"

    # Debug: print what we received
    print(f"\n🔍 Response keys: {list(data.keys())}")
    print(f"   output_base64: {'Yes' if data.get('output_base64') else 'No'}")
    print(f"   output_url: {'Yes' if data.get('output_url') else 'No'}")

    if data.get('output_base64'):
        # Decode base64 and save
        try:
            output_bytes = base64.b64decode(data['output_base64'])
            with open(output_filename, 'wb') as f:
                f.write(output_bytes)
            print(f"\n💾 Output saved: {output_filename}")
            print(f"   Size: {len(output_bytes)} bytes")
        except Exception as e:
            print(f"\n❌ Error saving output: {e}")
            sys.exit(1)
    elif 'output_url' in data:
        # Download from URL
        output_url = api_url + data['output_url']
        print(f"\n🔗 Downloading from: {output_url}")
        try:
            file_response = requests.get(output_url, timeout=30)
            file_response.raise_for_status()
            with open(output_filename, 'wb') as f:
                f.write(file_response.content)
            print(f"💾 Output saved: {output_filename}")
            print(f"   Size: {len(file_response.content)} bytes")
        except Exception as e:
            print(f"\n❌ Error downloading output: {e}")
            sys.exit(1)
    else:
        print(f"\n⚠️  No output received in response")
        sys.exit(1)

    print(f"\n🎉 Done!")


def main():
    parser = argparse.ArgumentParser(
        description='Test Typst/LaTeX compilation via Resume Builder API',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python test_compile.py -f resume.typ -t pdf
  python test_compile.py -f document.tex -t pdf
  python test_compile.py -f poster.typ -t png
        """
    )

    parser.add_argument(
        '-f', '--file',
        required=True,
        help='Path to Typst (.typ) or LaTeX (.tex) file'
    )

    parser.add_argument(
        '-t', '--type',
        required=True,
        choices=['pdf', 'png'],
        help='Output type (pdf or png)'
    )

    parser.add_argument(
        '--url',
        default='http://localhost:8000',
        help='API base URL (default: http://localhost:8000)'
    )

    args = parser.parse_args()

    compile_document(args.file, args.type, args.url)


if __name__ == "__main__":
    main()
