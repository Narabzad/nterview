#!/usr/bin/env python3
"""
Quick deployment script for Resume Search Engine
This script provides multiple deployment options
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return None

def install_ngrok():
    """Install ngrok for temporary public access"""
    print("🌐 Setting up ngrok for temporary public access...")
    
    # Try different installation methods
    methods = [
        ("pip install pyngrok", "Installing pyngrok via pip"),
        ("pip install ngrok", "Installing ngrok via pip"),
    ]
    
    for command, description in methods:
        if run_command(command, description):
            return True
    
    print("❌ Could not install ngrok automatically")
    print("Please install manually:")
    print("1. Go to https://ngrok.com/download")
    print("2. Download and install ngrok")
    print("3. Sign up for a free account")
    print("4. Get your auth token from https://dashboard.ngrok.com/get-started/your-authtoken")
    return False

def start_with_ngrok():
    """Start the app with ngrok tunnel"""
    print("🚀 Starting Resume Search Engine with ngrok...")
    
    # Check if ngrok is available
    ngrok_available = False
    try:
        subprocess.run(["ngrok", "--version"], check=True, capture_output=True)
        ngrok_available = True
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    
    if not ngrok_available:
        print("❌ ngrok not found. Please install it first.")
        print("Visit: https://ngrok.com/download")
        return False
    
    print("📋 Instructions:")
    print("1. Make sure your FastAPI app is running (python main.py)")
    print("2. In another terminal, run: ngrok http 8000")
    print("3. Copy the public URL (e.g., https://abc123.ngrok.io)")
    print("4. Share this URL with others!")
    print("")
    print("⚠️  Note: This URL will change each time you restart ngrok")
    print("   For permanent deployment, use Render or Railway")
    
    return True

def show_deployment_options():
    """Show all deployment options"""
    print("🚀 Resume Search Engine - Deployment Options")
    print("=" * 50)
    print("")
    print("1. 🌐 Quick Test (ngrok) - Temporary public URL")
    print("   - Fastest way to get a public URL")
    print("   - URL changes each time")
    print("   - Good for testing and demos")
    print("")
    print("2. 🎯 Render (Recommended) - Permanent deployment")
    print("   - Free tier available")
    print("   - Easy GitHub integration")
    print("   - Permanent URL")
    print("")
    print("3. 🚂 Railway - Alternative permanent deployment")
    print("   - Free tier available")
    print("   - Good performance")
    print("   - Permanent URL")
    print("")
    print("4. 📋 Manual deployment instructions")
    print("")
    
    choice = input("Choose an option (1-4): ").strip()
    
    if choice == "1":
        start_with_ngrok()
    elif choice == "2":
        print("")
        print("🎯 Deploy to Render:")
        print("1. Push your code to GitHub")
        print("2. Go to https://render.com")
        print("3. Connect your GitHub repo")
        print("4. Use these settings:")
        print("   - Build Command: pip install -r requirements.txt")
        print("   - Start Command: uvicorn main:app --host 0.0.0.0 --port $PORT")
        print("5. Deploy!")
    elif choice == "3":
        print("")
        print("🚂 Deploy to Railway:")
        print("1. Install Railway CLI: npm install -g @railway/cli")
        print("2. Login: railway login")
        print("3. Deploy: railway up")
    elif choice == "4":
        print("")
        print("📋 Manual Deployment Steps:")
        print("1. Push code to GitHub")
        print("2. Choose a platform (Render/Railway/Heroku)")
        print("3. Connect your repository")
        print("4. Configure build settings")
        print("5. Deploy!")
        print("")
        print("See DEPLOYMENT.md for detailed instructions")
    else:
        print("❌ Invalid choice")

if __name__ == "__main__":
    print("🔍 Resume Search Engine - Quick Deploy")
    print("=====================================")
    print("")
    
    # Check if we're in the right directory
    if not os.path.exists("main.py"):
        print("❌ Error: main.py not found")
        print("Please run this script from the project directory")
        sys.exit(1)
    
    show_deployment_options()
