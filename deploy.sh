#!/bin/bash

# Resume Search Engine - Quick Deploy Script
# This script helps you deploy your FastAPI app to various platforms

echo "🚀 Resume Search Engine - Deployment Helper"
echo "=========================================="

# Check if git is initialized
if [ ! -d ".git" ]; then
    echo "📁 Initializing Git repository..."
    git init
    git add .
    git commit -m "Initial commit - Resume Search Engine"
    echo "✅ Git repository initialized"
fi

echo ""
echo "Choose your deployment platform:"
echo "1. Render (Recommended - Free tier available)"
echo "2. Railway (Alternative - Free tier available)"
echo "3. Heroku (Paid - No free tier)"
echo "4. Quick test with ngrok (Temporary public access)"
echo "5. Exit"
echo ""

read -p "Enter your choice (1-5): " choice

case $choice in
    1)
        echo ""
        echo "🎯 Deploying to Render..."
        echo ""
        echo "Steps to deploy on Render:"
        echo "1. Push your code to GitHub:"
        echo "   git remote add origin https://github.com/YOUR_USERNAME/resume-search-engine.git"
        echo "   git push -u origin main"
        echo ""
        echo "2. Go to https://render.com and:"
        echo "   - Sign up/login with GitHub"
        echo "   - Click 'New +' → 'Web Service'"
        echo "   - Connect your GitHub repository"
        echo "   - Use these settings:"
        echo "     * Build Command: pip install -r requirements.txt"
        echo "     * Start Command: uvicorn main:app --host 0.0.0.0 --port \$PORT"
        echo "     * Environment: Python 3"
        echo "   - Click 'Create Web Service'"
        echo ""
        echo "3. Your app will be available at: https://your-app-name.onrender.com"
        ;;
    2)
        echo ""
        echo "🚂 Deploying to Railway..."
        echo ""
        echo "Steps to deploy on Railway:"
        echo "1. Install Railway CLI:"
        echo "   npm install -g @railway/cli"
        echo ""
        echo "2. Deploy:"
        echo "   railway login"
        echo "   railway init"
        echo "   railway up"
        echo ""
        echo "3. Your app will be available at the URL provided by Railway"
        ;;
    3)
        echo ""
        echo "🟣 Deploying to Heroku..."
        echo ""
        echo "Steps to deploy on Heroku:"
        echo "1. Install Heroku CLI and login:"
        echo "   heroku login"
        echo ""
        echo "2. Create and deploy:"
        echo "   heroku create your-app-name"
        echo "   git push heroku main"
        echo ""
        echo "3. Your app will be available at: https://your-app-name.herokuapp.com"
        ;;
    4)
        echo ""
        echo "🌐 Quick test with ngrok..."
        echo ""
        echo "This creates a temporary public URL for testing:"
        echo ""
        echo "1. Install ngrok:"
        echo "   pip install pyngrok"
        echo ""
        echo "2. Start your app:"
        echo "   python main.py"
        echo ""
        echo "3. In another terminal, run:"
        echo "   ngrok http 8000"
        echo ""
        echo "4. Use the public URL provided by ngrok"
        echo "   (Note: This is temporary and will change each time)"
        ;;
    5)
        echo "👋 Goodbye!"
        exit 0
        ;;
    *)
        echo "❌ Invalid choice. Please run the script again."
        exit 1
        ;;
esac

echo ""
echo "📋 Additional Notes:"
echo "- Free tiers have limitations (CPU time, memory, etc.)"
echo "- File uploads will be lost on restart with free tiers"
echo "- For production use, consider paid tiers"
echo "- Add authentication if needed for production"
echo ""
echo "🎉 Happy deploying!"
