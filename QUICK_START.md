# ⚡ Quick Start (TL;DR)

## 1. Get API Keys
- OpenAI: https://platform.openai.com/api-keys
- Serper: https://serper.dev
- Reddit: https://www.reddit.com/prefs/apps
- Supabase: https://supabase.com (create project, run SQL migration)

## 2. Backend Setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Mac/Linux
pip install -r requirements.txt
# Create .env file with your keys (see SETUP.md)
uvicorn main:app --reload
```

## 3. Frontend Setup (New Terminal)
```bash
cd frontend
npm install
# Create .env.local file with your keys (see SETUP.md)
npm run dev
```

## 4. Open Browser
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 5. Test It
1. Enter subreddits: `entrepreneur, SaaS, startups`
2. Click "Scout Ideas"
3. Wait 1-3 minutes
4. Click "Refresh" to see results

**Full guide:** See `GETTING_STARTED.md` for detailed instructions.

