# Resume Search Engine Deployment

This FastAPI application can be deployed to various cloud platforms. Here are the recommended options:

## Option 1: Render (Recommended - Free Tier Available)

### Steps:
1. **Push your code to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/yourusername/resume-search-engine.git
   git push -u origin main
   ```

2. **Deploy on Render**:
   - Go to [render.com](https://render.com)
   - Sign up/login with GitHub
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Use these settings:
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
     - **Environment**: Python 3
   - Click "Create Web Service"

## Option 2: Railway (Alternative - Free Tier Available)

### Steps:
1. **Install Railway CLI**:
   ```bash
   npm install -g @railway/cli
   ```

2. **Deploy**:
   ```bash
   railway login
   railway init
   railway up
   ```

## Option 3: Heroku (Paid - No Free Tier)

### Steps:
1. **Install Heroku CLI**
2. **Create Procfile** (already created)
3. **Deploy**:
   ```bash
   heroku create your-app-name
   git push heroku main
   ```

## Option 4: DigitalOcean App Platform

### Steps:
1. **Push to GitHub**
2. **Connect to DigitalOcean App Platform**
3. **Configure build settings**

## Environment Variables

For production deployment, you may want to set these environment variables:
- `PYTHON_VERSION`: 3.11
- `PORT`: (automatically set by platform)

## File Structure for Deployment

Make sure these files are in your repository root:
- `main.py` (FastAPI app)
- `requirements.txt` (dependencies)
- `Procfile` (for Heroku)
- `railway.json` (for Railway)
- `render.yaml` (for Render)

## Notes

- **Free tiers** have limitations (CPU time, memory, etc.)
- **File storage** is ephemeral on free tiers (files uploaded will be lost on restart)
- **For production**, consider paid tiers for better performance and persistence
- **Security**: Add authentication if needed for production use

## Quick Start Commands

```bash
# For local testing with public access (temporary)
pip install ngrok
ngrok http 8000

# For permanent deployment
# Choose one of the options above
```
