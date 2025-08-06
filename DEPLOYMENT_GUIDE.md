# Deploying Your Enhanced Chatbot to Vercel

## Prerequisites
1. A GitHub account
2. A Vercel account (free)
3. Git installed on your computer

## Step 1: Create a GitHub Repository

### Option A: Using GitHub Desktop (Recommended for beginners)
1. Download and install GitHub Desktop
2. Create a new repository:
   - Name: `enhanced-chatbot-api`
   - Description: `Flask chatbot with spell correction`
   - Make it public
3. Add all files from your chatbot folder to the repository
4. Commit and push to GitHub

### Option B: Using Command Line
```bash
# Navigate to your chatbot folder
cd e:\chatbot

# Initialize git repository
git init

# Add all files
git add .

# Commit files
git commit -m "Initial commit: Enhanced chatbot with spell correction"

# Create repository on GitHub (you'll need to do this on GitHub.com first)
# Then add the remote origin
git remote add origin https://github.com/YOUR_USERNAME/enhanced-chatbot-api.git

# Push to GitHub
git push -u origin main
```

## Step 2: Deploy to Vercel

1. **Go to Vercel**: Visit [vercel.com](https://vercel.com)

2. **Sign up/Login**: Use your GitHub account to sign up or login

3. **Import Project**:
   - Click "New Project"
   - Select "Import Git Repository"
   - Choose your `enhanced-chatbot-api` repository

4. **Configure Project**:
   - Project Name: `enhanced-chatbot-api` (or any name you prefer)
   - Framework Preset: `Other`
   - Root Directory: `./` (default)
   - Build Command: Leave empty
   - Output Directory: Leave empty
   - Install Command: `pip install -r requirements_vercel.txt`

5. **Deploy**:
   - Click "Deploy"
   - Wait for the deployment to complete (usually 1-2 minutes)

## Step 3: Test Your Deployed Chatbot

Once deployed, you'll get a URL like: `https://your-project-name.vercel.app`

### Test the API endpoints:

1. **Home page**: `https://your-project-name.vercel.app/`
2. **Chat endpoint**: `https://your-project-name.vercel.app/chat`
3. **Health check**: `https://your-project-name.vercel.app/health`
4. **Spell correction test**: `https://your-project-name.vercel.app/test-spelling`

### Example API calls:

```javascript
// Test the chat endpoint
fetch('https://your-project-name.vercel.app/chat', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    message: 'Helo, wat prodcts do u sel?'
  })
})
.then(response => response.json())
.then(data => console.log(data));
```

## Files Included in Deployment

✅ `app_vercel.py` - Optimized Flask app for Vercel
✅ `intents.json` - Your chatbot's knowledge base
✅ `vercel.json` - Vercel configuration
✅ `requirements_vercel.txt` - Python dependencies

## Features Available in Deployed Version

🚀 **Spell Correction**: Automatically fixes common typos
🎯 **Smart Matching**: Uses fuzzy matching to understand user intent
📊 **Confidence Scoring**: Shows how confident the bot is in its response
🌍 **CORS Support**: Can be used from any website
⚡ **Fast Response**: Optimized for Vercel's serverless environment

## Troubleshooting

### If deployment fails:
1. Check that all files are in your GitHub repository
2. Make sure `requirements_vercel.txt` contains the correct dependencies
3. Verify that `vercel.json` is properly formatted

### If the chatbot doesn't respond correctly:
1. Check the `/health` endpoint to ensure the API is running
2. Verify that `intents.json` was uploaded correctly
3. Test with simple messages first

## Custom Domain (Optional)
Once deployed, you can add a custom domain in your Vercel dashboard under "Domains".

## Environment Variables (If Needed)
If you need to add environment variables later:
1. Go to your project in Vercel dashboard
2. Navigate to "Settings" > "Environment Variables"
3. Add any required variables

Your enhanced chatbot with spell correction is now live on Vercel! 🎉
