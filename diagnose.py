#!/usr/bin/env python3

import os
import sys
import importlib.util

print("🔍 Coral Studio Agent Diagnostic Tool")
print("=" * 50)

# Check Python version
print(f"Python Version: {sys.version}")

# Check if .env exists and load it
env_vars = {}
if os.path.exists('.env'):
    print("✅ .env file found")
    try:
        with open('.env', 'r') as f:
            for line in f:
                if '=' in line and not line.strip().startswith('#'):
                    key, value = line.strip().split('=', 1)
                    env_vars[key] = value
        print(f"   Loaded {len(env_vars)} environment variables")

        # Show key variables
        key_vars = ['CORAL_AGENT_ID', 'CORAL_SSE_URL', 'MODEL_PROVIDER', 'USE_MOCK']
        for var in key_vars:
            if var in env_vars:
                print(f"   {var}: {env_vars[var]}")
    except Exception as e:
        print(f"⚠️ Error reading .env: {e}")
else:
    print("❌ .env file not found")

print()

# Check required files
required_files = [
    'app.py',
    'coral-studio-agent.py',
    'coral-agent.toml',
    'requirements.txt',
    'run-agent.sh'
]

print("📁 File Check:")
for file in required_files:
    if os.path.exists(file):
        size = os.path.getsize(file)
        print(f"   ✅ {file} ({size} bytes)")
    else:
        print(f"   ❌ {file} - MISSING")

print()

# Check virtual environment
if os.path.exists('venv'):
    print("✅ Virtual environment 'venv' found")
else:
    print("❌ Virtual environment 'venv' not found")
    print("   Run: python3 -m venv venv")

print()

# Check Python packages
print("📦 Package Check:")
packages = [
    'dotenv',
    'requests',
    'flask',
    'langchain',
    'urllib.parse'
]

for pkg in packages:
    try:
        if pkg == 'dotenv':
            import dotenv
        elif pkg == 'urllib.parse':
            import urllib.parse
        else:
            __import__(pkg)
        print(f"   ✅ {pkg}")
    except ImportError:
        print(f"   ❌ {pkg} - NOT INSTALLED")

print()

# Check Flask app if it exists
if os.path.exists('app.py'):
    print("🔍 Checking app.py structure...")
    try:
        with open('app.py', 'r') as f:
            content = f.read()

        if 'Flask' in content:
            print("   ✅ Flask app detected")
        if '/api/health' in content:
            print("   ✅ Health endpoint found")
        if '/generate_code' in content:
            print("   ✅ Generate code endpoint found")
        if 'PROBLEMS_DB' in content:
            print("   ✅ Problems database found")

    except Exception as e:
        print(f"   ⚠️ Error reading app.py: {e}")

print()

# Check coral agent file
if os.path.exists('coral-studio-agent.py'):
    print("🔍 Checking coral-studio-agent.py structure...")
    try:
        with open('coral-studio-agent.py', 'r') as f:
            content = f.read()

        if 'MultiServerMCPClient' in content:
            print("   ✅ MCP Client import found")
        if 'wait_for_mentions' in content:
            print("   ✅ Wait for mentions logic found")
        if 'send_message' in content:
            print("   ✅ Send message logic found")
        if 'solve_coding_problem' in content:
            print("   ✅ Coding problem solver found")

    except Exception as e:
        print(f"   ⚠️ Error reading coral-studio-agent.py: {e}")

print()
print("🚀 Next Steps:")
if not os.path.exists('venv'):
    print("   1. Create virtual environment: python3 -m venv venv")
    print("   2. Activate it: source venv/bin/activate")
    print("   3. Install packages: pip install -r requirements.txt")
else:
    print("   1. Activate virtual environment: source venv/bin/activate")
    print("   2. Install/update packages: pip install -r requirements.txt")

print("   3. Test Flask: python app.py")
print("   4. Run agent: bash run-agent.sh")