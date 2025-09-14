#!/usr/bin/env python3
"""
Simple script to create ngrok tunnel and get public URL
"""

import subprocess
import time
import requests
import json
import sys

def create_ngrok_tunnel():
    """Create ngrok tunnel and return public URL"""
    print("🚀 Creating ngrok tunnel...")
    
    try:
        # Start ngrok in background
        process = subprocess.Popen(['ngrok', 'http', '8000'], 
                                 stdout=subprocess.PIPE, 
                                 stderr=subprocess.PIPE)
        
        # Wait a bit for ngrok to start
        time.sleep(3)
        
        # Get tunnel info from ngrok API
        try:
            response = requests.get('http://localhost:4040/api/tunnels', timeout=5)
            if response.status_code == 200:
                data = response.json()
                tunnels = data.get('tunnels', [])
                
                for tunnel in tunnels:
                    if tunnel.get('proto') == 'https':
                        public_url = tunnel['public_url']
                        print("\n" + "="*60)
                        print("🌐 SUCCESS! Your Resume Search Engine is now PUBLIC!")
                        print("="*60)
                        print(f"🔗 Public URL: {public_url}")
                        print("="*60)
                        print("✅ Anyone can now access your app using this URL!")
                        print("📱 Share this link with friends, colleagues, or anyone!")
                        print("")
                        print("⚠️  Note: This URL will change when you restart ngrok")
                        print("   For a permanent URL, deploy to Render or Railway")
                        print("="*60)
                        return public_url
                
                print("❌ No HTTPS tunnel found")
                return None
            else:
                print(f"❌ Failed to get tunnel info: HTTP {response.status_code}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Could not connect to ngrok API: {e}")
            print("Make sure ngrok is running and accessible")
            return None
            
    except FileNotFoundError:
        print("❌ ngrok not found. Please install it first:")
        print("1. Go to https://ngrok.com/download")
        print("2. Download and install ngrok")
        print("3. Sign up for a free account")
        print("4. Get your auth token from https://dashboard.ngrok.com/get-started/your-authtoken")
        print("5. Run: ngrok config add-authtoken YOUR_TOKEN")
        return None
    except Exception as e:
        print(f"❌ Error creating tunnel: {e}")
        return None

def check_app_status():
    """Check if the FastAPI app is running"""
    try:
        response = requests.get('http://localhost:8000/health', timeout=5)
        if response.status_code == 200:
            print("✅ FastAPI app is running on localhost:8000")
            return True
        else:
            print(f"❌ FastAPI app returned status {response.status_code}")
            return False
    except requests.exceptions.RequestException:
        print("❌ FastAPI app is not running on localhost:8000")
        print("Please start it first with: python main.py")
        return False

if __name__ == "__main__":
    print("🔍 Resume Search Engine - Public Access Setup")
    print("=" * 50)
    
    # Check if app is running
    if not check_app_status():
        print("\n📋 To start your app:")
        print("1. Run: python main.py")
        print("2. Wait for 'Application startup complete'")
        print("3. Then run this script again")
        sys.exit(1)
    
    # Create tunnel
    public_url = create_ngrok_tunnel()
    
    if public_url:
        print(f"\n🎉 Your app is now live at: {public_url}")
        print("\n📋 Next steps:")
        print("1. Test the URL in your browser")
        print("2. Share it with others")
        print("3. Upload some resume files and test the search!")
    else:
        print("\n❌ Failed to create public tunnel")
        print("\n📋 Alternative options:")
        print("1. Use Render for permanent deployment")
        print("2. Use Railway for permanent deployment")
        print("3. Check ngrok installation and authentication")
