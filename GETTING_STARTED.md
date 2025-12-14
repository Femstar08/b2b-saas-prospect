# 🚀 Getting Started - Development Guide

Follow these steps in order to get your Reddit B2B SaaS Scout running.

## 📋 Prerequisites Checklist

Before starting, make sure you have:
- [ ] Python 3.9+ installed (`python --version`)
- [ ] Node.js 18+ installed (`node --version`)
- [ ] A Supabase account (free tier works)
- [ ] An OpenAI API key with GPT-4o access
- [ ] A Serper.dev API key (for web search)
- [ ] Reddit API credentials

---

## Step 1: Get API Keys & Credentials

### 1.1 OpenAI API Key
1. Go to https://platform.openai.com/api-keys
2. Create a new API key
3. Copy it (you'll need it for `OPENAI_API_KEY`)

### 1.2 Serper.dev API Key (Web Search)
1. Go to https://serper.dev
2. Sign up for free account (2500 searches/month free)
3. Get your API key from dashboard
4. Copy it (you'll need it for `SERPER_API_KEY`)

### 1.3 Reddit API Credentials
1. Go to https://www.reddit.com/prefs/apps
2. Click "create another app..." or "create app"
3. Choose "script" as the app type
4. Fill in name (e.g., "RedditB2BScout")
5. Note your **client ID** (under the app name)
6. Note your **secret** (the "secret" field)
7. You'll need these for `REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET`

### 1.4 Supabase Setup
1. Go to https://supabase.com and create a new project
2. Wait for project to finish setting up (~2 minutes)
3. Go to **SQL Editor** in the left sidebar
4. Open `supabase/migrations/001_initial_schema.sql` from this project
5. Copy the entire SQL content
6. Paste it into the SQL Editor and click **Run**
7. Go to **Settings** → **API**
8. Copy:
   - **Project URL** → `SUPABASE_URL`
   - **service_role key** (secret) → `SUPABASE_KEY` (backend)
   - **anon public key** → `NEXT_PUBLIC_SUPABASE_ANON_KEY` (frontend)

---

## Step 2: Backend Setup

### 2.1 Navigate to Backend Directory
```bash
cd backend
```

### 2.2 Create Python Virtual Environment
```bash
# Windows (use 'py' command)
py -m venv venv
.\venv\Scripts\Activate.ps1

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

**Note:** On Windows, if `python` doesn't work, use `py` instead. This is the Python launcher.

You should see `(venv)` in your terminal prompt.

### 2.3 Install Dependencies
```bash
pip install -r requirements.txt
```

### 2.4 Create Environment File
Create a file named `.env` in the `backend/` directory:

**Windows (PowerShell):**
```powershell
New-Item -Path .env -ItemType File
```

**Mac/Linux:**
```bash
touch .env
```

### 2.5 Fill in `.env` File
Open `backend/.env` and add:

```env
OPENAI_API_KEY=sk-your-actual-key-here
SERPER_API_KEY=your-actual-serper-key-here
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=your-service-role-key-here
REDDIT_CLIENT_ID=your-reddit-client-id-here
REDDIT_CLIENT_SECRET=your-reddit-secret-here
REDDIT_USER_AGENT=RedditB2BScout/1.0
```

**⚠️ Replace all placeholder values with your actual keys!**

### 2.6 Start Backend Server
```bash
uvicorn main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

✅ **Backend is running!** Keep this terminal open.

**Test it:** Open http://localhost:8000 in your browser. You should see:
```json
{"status":"healthy","service":"Reddit B2B SaaS Scout API","version":"1.0.0"}
```

---

## Step 3: Frontend Setup

### 3.1 Open a NEW Terminal Window
Keep the backend running in the first terminal, open a new one.

### 3.2 Navigate to Frontend Directory
```bash
cd frontend
```

### 3.3 Install Dependencies
```bash
npm install
```

This may take 1-2 minutes.

### 3.4 Create Environment File
Create a file named `.env.local` in the `frontend/` directory:

**Windows (PowerShell):**
```powershell
New-Item -Path .env.local -ItemType File
```

**Mac/Linux:**
```bash
touch .env.local
```

### 3.5 Fill in `.env.local` File
Open `frontend/.env.local` and add:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_SUPABASE_URL=https://xxxxx.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key-here
```

**⚠️ Replace with your actual Supabase values!**

### 3.6 Start Frontend Server
```bash
npm run dev
```

You should see:
```
  ▲ Next.js 14.0.3
  - Local:        http://localhost:3000
```

✅ **Frontend is running!**

### 3.7 Open the App
Open http://localhost:3000 in your browser.

You should see the **Reddit B2B SaaS Scout** interface!

---

## Step 4: Test the System

### 4.1 Test Scout Functionality
1. In the browser, you should see a "Scout Ideas" form
2. Enter some subreddits (e.g., `entrepreneur, SaaS, startups`)
3. Set posts per subreddit to `5` (for testing)
4. Click **"🚀 Scout Ideas"**
5. You should see: "Scouting started! Processing X posts..."

### 4.2 Wait for Processing
- Each idea takes ~10-30 seconds to process (LLM calls + web search)
- For 5 posts, expect ~1-3 minutes total
- Check the backend terminal for progress logs

### 4.3 View Results
1. After a few minutes, click **"Refresh"** button
2. You should see discovered ideas with scores
3. Try the filters (score range, subreddit, sorting)

---

## 🎉 You're Ready!

Your system is now running. Here's what you have:

- ✅ Backend API running on http://localhost:8000
- ✅ Frontend app running on http://localhost:3000
- ✅ Database schema created in Supabase
- ✅ All agents ready to process ideas

---

## 🐛 Troubleshooting

### Backend Issues

**"Module not found" errors:**
```bash
# Make sure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt
```

**"API key not found" errors:**
- Check that `.env` file exists in `backend/` directory
- Verify all keys are filled in (no placeholders)
- Restart the backend server after changing `.env`

**"Supabase connection error":**
- Verify `SUPABASE_URL` and `SUPABASE_KEY` are correct
- Check that you used the **service_role** key (not anon key)

### Frontend Issues

**"Cannot connect to API":**
- Make sure backend is running on port 8000
- Check `NEXT_PUBLIC_API_URL` in `.env.local`
- Restart frontend after changing `.env.local`

**"Build errors":**
```bash
# Delete node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

**"Styling not working":**
- Make sure Tailwind CSS is installed: `npm install -D tailwindcss`
- Restart the dev server

### Processing Issues

**"No ideas saved":**
- Check backend terminal for error messages
- Verify OpenAI API key has GPT-4o access
- Check Serper API key is valid
- Verify Reddit credentials are correct

**"Slow processing":**
- This is normal! Each idea requires multiple LLM calls
- Processing happens in background, be patient
- Check API rate limits if very slow

---

## 📚 Next Steps

1. **Explore the API:** Visit http://localhost:8000/docs for interactive API docs
2. **Check Database:** Go to Supabase → Table Editor → `ideas` table
3. **Customize Prompts:** Edit files in `backend/agents/` to adjust agent behavior
4. **Add Features:** Extend the frontend with new filters or views

---

## 💡 Development Tips

- **Backend logs:** Watch the terminal running `uvicorn` for real-time processing logs
- **Frontend hot reload:** Changes to React components auto-reload
- **API testing:** Use http://localhost:8000/docs for testing endpoints
- **Database inspection:** Supabase dashboard shows all saved ideas

Happy scouting! 🚀

