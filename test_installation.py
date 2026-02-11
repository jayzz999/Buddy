#!/usr/bin/env python3
"""
Buddy - Installation Test Script

This script verifies that all dependencies are installed correctly
and the environment is properly configured.

Run this before starting the application:
    python test_installation.py
"""

import sys
import os
from typing import List, Tuple

def print_header(text: str):
    """Print a formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)

def check_python_version() -> Tuple[bool, str]:
    """Check if Python version is 3.9 or higher"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 9:
        return True, f"✅ Python {version.major}.{version.minor}.{version.micro}"
    else:
        return False, f"❌ Python {version.major}.{version.minor}.{version.micro} (Requires 3.9+)"

def check_imports() -> List[Tuple[str, bool, str]]:
    """Check if all required packages can be imported"""
    packages = [
        ("streamlit", "Streamlit"),
        ("langchain", "LangChain"),
        ("langchain_openai", "LangChain OpenAI"),
        ("langchain_anthropic", "LangChain Anthropic"),
        ("langchain_community", "LangChain Community"),
        ("faiss", "FAISS"),
        ("chromadb", "ChromaDB"),
        ("pypdf", "PyPDF"),
        ("langdetect", "Language Detection"),
        ("dotenv", "Python Dotenv"),
        ("openai", "OpenAI SDK"),
        ("anthropic", "Anthropic SDK"),
    ]

    results = []
    for module, name in packages:
        try:
            __import__(module)
            results.append((name, True, "✅ Installed"))
        except ImportError as e:
            results.append((name, False, f"❌ Missing: {str(e)}"))

    return results

def check_env_file() -> Tuple[bool, str]:
    """Check if .env file exists and has API keys"""
    if not os.path.exists('.env'):
        return False, "❌ .env file not found (run: cp .env.example .env)"

    with open('.env', 'r') as f:
        content = f.read()

    has_openai = 'OPENAI_API_KEY' in content and 'your_openai_api_key_here' not in content
    has_anthropic = 'ANTHROPIC_API_KEY' in content and 'your_anthropic_api_key_here' not in content

    if has_openai or has_anthropic:
        providers = []
        if has_openai:
            providers.append("OpenAI")
        if has_anthropic:
            providers.append("Anthropic")
        return True, f"✅ .env configured ({', '.join(providers)})"
    else:
        return False, "❌ .env file exists but no API keys configured"

def check_files() -> List[Tuple[str, bool]]:
    """Check if all required files exist"""
    required_files = [
        "main.py",
        "requirements.txt",
        "README.md",
        "QUICKSTART.md",
        ".env.example",
    ]

    results = []
    for file in required_files:
        exists = os.path.exists(file)
        results.append((file, exists))

    return results

def main():
    """Run all checks"""
    print_header("Buddy - Installation Test")

    # Check Python version
    print("\n📌 Python Version Check:")
    success, message = check_python_version()
    print(f"   {message}")
    if not success:
        print("\n⚠️  Please upgrade to Python 3.9 or higher")
        sys.exit(1)

    # Check required files
    print("\n📌 Required Files Check:")
    file_results = check_files()
    all_files_exist = True
    for file, exists in file_results:
        status = "✅" if exists else "❌"
        print(f"   {status} {file}")
        if not exists:
            all_files_exist = False

    if not all_files_exist:
        print("\n⚠️  Some required files are missing")

    # Check package imports
    print("\n📌 Package Installation Check:")
    import_results = check_imports()
    all_installed = True
    for name, success, message in import_results:
        print(f"   {message:<40} ({name})")
        if not success:
            all_installed = False

    if not all_installed:
        print("\n⚠️  Some packages are missing. Run: pip install -r requirements.txt")

    # Check environment configuration
    print("\n📌 Environment Configuration Check:")
    env_success, env_message = check_env_file()
    print(f"   {env_message}")
    if not env_success:
        print("\n⚠️  Please configure your .env file:")
        print("   1. Copy .env.example to .env")
        print("   2. Add your OPENAI_API_KEY or ANTHROPIC_API_KEY")

    # Final verdict
    print_header("Test Results")

    if all_files_exist and all_installed and env_success:
        print("\n🎉 SUCCESS! All checks passed.")
        print("\n✨ You're ready to run Buddy!")
        print("\nTo start the application, run:")
        print("   streamlit run main.py")
        print("\n")
        return 0
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        print("\nFor help, see:")
        print("   - README.md (detailed documentation)")
        print("   - QUICKSTART.md (5-minute setup guide)")
        print("\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
