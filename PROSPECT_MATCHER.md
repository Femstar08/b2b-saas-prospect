# ProspectMatcherUK Documentation

## Overview

ProspectMatcherUK is a multi-platform prospect discovery and scoring system integrated into the Reddit B2B SaaS Scout. It discovers, classifies, and scores potential business partners and allies across LinkedIn, X/Twitter, YouTube, Reddit, Medium, Quora, and web sources.

## Features

### Multi-Platform Search
- Search across 7 platforms: LinkedIn, X/Twitter, YouTube, Reddit, Medium, Quora, Web
- Keyword-based search with country filtering
- UK-focused subreddit support (r/UKPersonalFinance, r/UKProperty, etc.)
- Question prioritization for high-intent prospects

### Classification System

#### Role Tags
- **founder**: Founders, co-founders, owners, CEOs
- **technical_builder**: Developers, engineers, CTOs, technical builders
- **marketer_with_audience**: Content creators with significant audiences
- **general_entrepreneur**: Consultants, freelancers, coaches, business owners
- **investor**: Angel investors, VCs, venture partners
- **operator**: COOs, operations leads, service managers
- **community_builder**: Community leads, meetup hosts

#### Relationship Tags
- **competitor_candidate**: Similar service mix and overlapping ICP
- **collaborator_candidate**: Overlapping domain but complementary skills
- **helper_expert**: Senior experts who share knowledge
- **ally_candidate**: Partnership-oriented language
- **investor_candidate**: Potential investors matching domains
- **investee_candidate**: Early-stage founders seeking investment
- **mentor_candidate**: Senior professionals offering mentorship
- **mentee_candidate**: Ambitious junior/mid-level professionals

#### Tiers
- **Wealth Tiers**: high_net_worth, upper_mid, early_stage_or_emerging, unknown
- **Potential Tiers**: high_potential, medium_potential, low_potential

### Scoring System

Each prospect is scored across multiple dimensions:

1. **Business Alignment Score** (20% weight): Keyword overlap and service similarity
2. **Technical Synergy Score** (15% weight): Complementary technical skills
3. **Audience Score** (10% weight): Follower counts and content reach
4. **Wealth Potential Score** (10% weight): Based on wealth tier
5. **Openness Score** (20% weight): Receptiveness to collaboration
6. **Question Quality Score** (10% weight): Specificity and detail of questions
7. **Intent Score** (15% weight): Urgency, budget, timelines, professional-seeking
8. **Decision Stage Score** (10% weight): research (30), comparison (60), ready to act (90), actively seeking (100)

**Overall Score**: Weighted combination with boosts:
- +10 points if intent_score > 80
- +15 points if decision_stage_score = 100

### Question Detection

The system prioritizes prospects asking questions:
- Detects question patterns: "how do I", "how to", "need help with", etc.
- Analyzes question quality: specificity, detail, clarity
- Scores intent: urgency, budget mentions, timelines, professional-seeking language
- Focuses on UK finance/property questions

## API Endpoints

### POST /api/prospects/search
Search for prospects across platforms.

**Request Body:**
```json
{
  "keywords": ["property", "finance"],
  "includePlatforms": ["reddit", "x", "youtube"],
  "countryFilter": "UK",
  "maxResults": 100,
  "minOverallScore": 50,
  "onlyNewProfiles": false
}
```

**Response:**
```json
{
  "message": "Processing prospects for 2 keywords",
  "profiles_processed": 0,
  "profiles_saved": 0
}
```

### GET /api/prospects
Fetch prospect profiles with filtering.

**Query Parameters:**
- `limit`: Number of results (default: 100)
- `offset`: Pagination offset (default: 0)
- `order_by`: Column to sort by (default: "overall_score")
- `ascending`: Sort order (default: false)
- `min_overall_score`: Minimum score filter
- `platform`: Platform filter
- `country_filter`: Country filter
- `role_tag`: Filter by role tag
- `relationship_tag`: Filter by relationship tag

### GET /api/prospects/{prospect_id}
Get full details of a specific prospect.

## Database Schema

The `prospect_profiles` table stores:
- Profile identification (name, username, profile_url, platform)
- Basic info (location, headline, bio, company)
- Engagement metrics (followers, subscribers, karma)
- Classification fields (role_tags, relationship_tags, wealth_tier, potential_tier)
- Scoring fields (all dimension scores + overall_score)
- Content fields (recent_content_sample, topics_detected)
- Metadata (data_source_run_id, country_filter, timestamps)

## Workflow

1. User submits search request with keywords and platforms
2. Platform crawlers fetch profiles matching keywords
3. Classification agents assign role and relationship tags
4. Tier classifiers assign wealth and potential tiers
5. Scoring agents calculate all dimension scores
6. Overall score is calculated with weighted components
7. Profiles are deduplicated and saved to Supabase
8. Results are available via API and frontend

## Retention Rules

Profiles are always retained regardless of overall_score if tagged as:
- investor_candidate
- helper_expert
- question_asker

## Frontend

The frontend provides:
- Search form with platform selection
- Advanced filtering (score, platform, country, tags)
- Prospect cards with score breakdowns
- Tag visualization
- Profile links

## Configuration

Required environment variables:
- `APIFY_API_TOKEN`: For Apify Actor execution
- `TWITTER_BEARER_TOKEN`: For Twitter/X API
- `YOUTUBE_API_KEY`: For YouTube Data API
- `LINKEDIN_API_TOKEN`: For LinkedIn (if using official API)
- Plus existing keys: `OPENAI_API_KEY`, `SERPER_API_KEY`, `SUPABASE_URL`, `SUPABASE_KEY`, `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`

