# Quick Setup Guide

## Environment Variables

### Backend (.env)

Create `backend/.env` with:

```env
OPENAI_API_KEY=your_openai_api_key_here
SERPER_API_KEY=your_serper_api_key_here
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_supabase_service_role_key
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
REDDIT_USER_AGENT=RedditB2BScout/1.0
```

### Frontend (.env.local)

Create `frontend/.env.local` with:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_anon_key
```

## Quick Start Commands

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
# Create .env file (see above)
uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
# Create .env.local file (see above)
npm run dev
```

### Database
1. Create Supabase project
2. Run `supabase/migrations/001_initial_schema.sql` in SQL Editor
3. Get your API keys from Settings > API

See `INTEGRATION.md` for detailed setup instructions.

