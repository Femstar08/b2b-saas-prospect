# Reddit B2B SaaS Scout & ProspectMatcherUK

A unified multi-agent AI system that:
1. **Discovers, researches, scores, and explains B2B SaaS ideas from Reddit posts**
2. **Discovers, classifies, and scores prospects across multiple platforms (LinkedIn, X, YouTube, Reddit, Medium, Quora, Web)**

## 🏗️ Architecture

### Backend (FastAPI)

**B2B SaaS Idea Discovery:**
- **ExtractorAgent**: Extracts B2B SaaS ideas from Reddit posts
- **ResearchAgent**: Enriches ideas with web search insights
- **ContextAgent**: Merges Reddit + web data into summaries
- **ScoreAgent**: Scores ideas across 6 business dimensions
- **ExplainAgent**: Provides human-readable score explanations

**ProspectMatcherUK:**
- **Platform Crawlers**: LinkedIn, X/Twitter, YouTube, Reddit (enhanced), Medium, Quora, Web
- **Classification Agents**: Role, relationship, wealth tier, potential tier classifiers
- **Scoring Agents**: Business alignment, technical synergy, audience, openness, question quality, intent, decision stage
- **Overall Scorer**: Weighted composite score with boosts
- **Topic Extractor**: NLP-based topic detection

### Frontend (Next.js)
- **Ideas Dashboard**: Discover and score B2B SaaS ideas
- **Prospects Dashboard**: Discover and score prospects across platforms
- Modern React UI with filtering and sorting
- Real-time discovery dashboards

### Database (Supabase/Postgres)
- **ideas table**: Stores Reddit posts, extracted ideas, summaries, scores, and explanations
- **prospect_profiles table**: Stores prospect profiles with classifications and scores

## 🚀 Quick Start

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

### Environment Variables

Create `.env` files in both `backend/` and `frontend/`:

**backend/.env:**
```
OPENAI_API_KEY=your_openai_key
SERPER_API_KEY=your_serper_key
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
```

**frontend/.env.local:**
```
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_SUPABASE_URL=your_supabase_url
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_anon_key
```

## 📊 Scoring Criteria

Each idea is scored 0-100 across 6 dimensions:
- **Novelty** (20%): Uniqueness and innovation
- **Demand Signal** (20%): Market demand evidence
- **Feasibility** (15%): Technical & operational viability
- **Competition** (15%): Market saturation (low = high score)
- **Monetisability** (15%): Revenue potential
- **B2B Fit** (15%): Suitability for B2B market

## 🔄 Workflow

1. User triggers "Scout Ideas"
2. Reddit crawler fetches posts from specified subreddits
3. ExtractorAgent identifies B2B SaaS ideas
4. ResearchAgent enriches with web search
5. ContextAgent creates comprehensive summary
6. ScoreAgent calculates weighted score
7. ExplainAgent generates explanation
8. Results stored in Supabase

## 📁 Project Structure

```
.
├── backend/
│   ├── agents/
│   │   ├── extractor.py
│   │   ├── research.py
│   │   ├── context.py
│   │   ├── score.py
│   │   ├── explain.py
│   │   └── prospect/
│   │       ├── role_classifier.py
│   │       ├── relationship_classifier.py
│   │       ├── wealth_classifier.py
│   │       ├── potential_classifier.py
│   │       ├── openness_scorer.py
│   │       ├── business_alignment_scorer.py
│   │       ├── technical_synergy_scorer.py
│   │       ├── audience_scorer.py
│   │       ├── question_quality_scorer.py
│   │       ├── intent_scorer.py
│   │       ├── decision_stage_scorer.py
│   │       ├── overall_scorer.py
│   │       └── topic_extractor.py
│   ├── crawlers/
│   │   ├── reddit.py
│   │   ├── reddit_enhanced.py
│   │   ├── twitter.py
│   │   ├── youtube.py
│   │   ├── linkedin.py
│   │   ├── medium.py
│   │   ├── quora.py
│   │   └── web_search.py
│   ├── database/
│   │   ├── models.py
│   │   ├── prospect_models.py
│   │   └── supabase_client.py
│   ├── integrations/
│   │   └── apify_client.py
│   ├── utils/
│   │   ├── question_detector.py
│   │   └── intent_analyzer.py
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   ├── app/
│   │   ├── page.tsx (ideas)
│   │   └── prospects/
│   │       └── page.tsx
│   ├── components/
│   │   ├── IdeaCard.tsx
│   │   ├── ScoutForm.tsx
│   │   ├── FilterBar.tsx
│   │   ├── ProspectCard.tsx
│   │   ├── ProspectSearchForm.tsx
│   │   └── ProspectFilters.tsx
│   └── package.json
└── supabase/
    └── migrations/
        ├── 001_initial_schema.sql
        └── 002_prospect_profiles_schema.sql
```

## 📚 Documentation

- **README.md**: This file - overview and quick start
- **PROSPECT_MATCHER.md**: Detailed ProspectMatcherUK documentation
- **GETTING_STARTED.md**: Step-by-step setup guide
- **INTEGRATION.md**: Integration instructions
- **PROMPTS.md**: Agent prompt templates

