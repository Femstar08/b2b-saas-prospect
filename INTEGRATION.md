# Integration Instructions

This document provides step-by-step instructions for setting up and integrating the Reddit B2B SaaS Scout system.

## Prerequisites

1. **Python 3.9+** installed
2. **Node.js 18+** installed
3. **Supabase account** (free tier works)
4. **OpenAI API key** (GPT-4o access)
5. **Serper.dev API key** (for web search)
6. **Reddit API credentials** (create app at https://www.reddit.com/prefs/apps)

## Step 1: Supabase Setup

1. Create a new Supabase project at https://supabase.com
2. Go to SQL Editor
3. Run the migration file: `supabase/migrations/001_initial_schema.sql`
4. Note your project URL and service role key from Settings > API

## Step 2: Backend Setup

1. Navigate to backend directory:
   ```bash
   cd backend
   ```

2. Create virtual environment:
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Mac/Linux
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create `.env` file (copy from `.env.example`):
   ```bash
   cp .env.example .env
   ```

5. Fill in your `.env` file:
   ```env
   OPENAI_API_KEY=sk-...
   SERPER_API_KEY=...
   SUPABASE_URL=https://xxxxx.supabase.co
   SUPABASE_KEY=your_service_role_key
   REDDIT_CLIENT_ID=your_reddit_client_id
   REDDIT_CLIENT_SECRET=your_reddit_secret
   REDDIT_USER_AGENT=RedditB2BScout/1.0
   ```

6. Start the backend server:
   ```bash
   uvicorn main:app --reload
   ```

   Backend will run on http://localhost:8000

## Step 3: Frontend Setup

1. Navigate to frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Create `.env.local` file (copy from `.env.local.example`):
   ```bash
   cp .env.local.example .env.local
   ```

4. Fill in your `.env.local`:
   ```env
   NEXT_PUBLIC_API_URL=http://localhost:8000
   NEXT_PUBLIC_SUPABASE_URL=https://xxxxx.supabase.co
   NEXT_PUBLIC_SUPABASE_ANON_KEY=your_anon_key
   ```

5. Start the frontend:
   ```bash
   npm run dev
   ```

   Frontend will run on http://localhost:3000

## Step 4: Testing the System

1. Open http://localhost:3000 in your browser
2. Enter subreddits (e.g., `entrepreneur, SaaS, startups`)
3. Set posts per subreddit (e.g., 10)
4. Click "Scout Ideas"
5. Wait a few minutes for processing
6. Click "Refresh" to see discovered ideas

## API Endpoints

### POST `/api/scout`
Start scouting Reddit for ideas.

**Request Body**:
```json
{
  "subreddits": ["entrepreneur", "SaaS"],
  "limit": 10,
  "sort": "hot",
  "time_filter": "week"
}
```

**Response**:
```json
{
  "message": "Processing 20 posts in background",
  "ideas_processed": 20,
  "ideas_saved": 0
}
```

### GET `/api/ideas`
Fetch discovered ideas.

**Query Parameters**:
- `limit`: Number of results (default: 100)
- `offset`: Pagination offset (default: 0)
- `order_by`: Column to sort by (default: "created_at")
- `ascending`: Sort order (default: false)

**Response**:
```json
[
  {
    "id": "uuid",
    "idea_title": "AI-Powered Customer Support",
    "idea_description": "...",
    "score_total": 75.5,
    "reddit_title": "...",
    "reddit_subreddit": "entrepreneur",
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

### GET `/api/ideas/{idea_id}`
Get full details of a specific idea.

## Error Handling

The system includes fallback logic:

1. **ExtractorAgent**: If extraction fails, creates basic idea from post title
2. **ResearchAgent**: If search fails, continues without research data
3. **ContextAgent**: If summarization fails, creates basic summary
4. **ScoreAgent**: If scoring fails, returns neutral scores (50/100)
5. **ExplainAgent**: If explanation fails, generates basic explanation

## Database Schema

The `ideas` table stores:
- Reddit post metadata
- Extracted idea details
- Research results (JSONB)
- Context summaries
- Score breakdowns (6 dimensions)
- Explanations

See `supabase/migrations/001_initial_schema.sql` for full schema.

## Frontend Filtering

The frontend handles all filtering and sorting client-side:
- Score range filtering
- Subreddit filtering
- Sorting by score, date, title, subreddit
- Ascending/descending order

## Troubleshooting

### Backend Issues

1. **Import errors**: Ensure you're in the backend directory and virtual environment is activated
2. **API key errors**: Check `.env` file has all required keys
3. **Supabase connection**: Verify URL and key are correct
4. **Reddit API**: Ensure user agent is set correctly

### Frontend Issues

1. **API connection**: Check `NEXT_PUBLIC_API_URL` matches backend URL
2. **CORS errors**: Backend CORS is configured for localhost:3000 and 3001
3. **Build errors**: Run `npm install` again

### Processing Issues

1. **No ideas saved**: Check backend logs for errors
2. **Slow processing**: Each idea takes ~10-30 seconds (LLM calls + search)
3. **API rate limits**: OpenAI and Serper have rate limits; processing will slow down

## Production Deployment

### Backend (FastAPI)

1. Use a production ASGI server:
   ```bash
   gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

2. Set up environment variables on your hosting platform
3. Configure CORS for your frontend domain

### Frontend (Next.js)

1. Build for production:
   ```bash
   npm run build
   ```

2. Deploy to Vercel, Netlify, or your preferred platform
3. Update environment variables in deployment settings

### Supabase

1. Use production database (already configured in Supabase)
2. Set up Row Level Security (RLS) if needed
3. Configure backups

## Cost Estimation

Approximate costs per 100 ideas processed:
- **OpenAI GPT-4o**: ~$2-5 (depending on prompt length)
- **Serper.dev**: ~$0.50-1.00 (5 searches per idea)
- **Supabase**: Free tier sufficient for development

Total: ~$3-6 per 100 ideas

## Next Steps

1. Add authentication for multi-user support
2. Implement real-time updates using Supabase Realtime
3. Add email notifications for high-scoring ideas
4. Create detailed idea view pages
5. Add export functionality (CSV, JSON)
6. Implement idea bookmarking/favorites

