"""
Enhanced Reddit crawler for ProspectMatcherUK with UK subreddit support and question detection.
"""
import os
import praw
from typing import List, Dict, Any, Optional
from datetime import datetime
from database.prospect_models import ProspectProfile, Platform, ContentSample
from utils.question_detector import QuestionDetector


class RedditEnhancedCrawler:
    """Enhanced Reddit crawler for prospect discovery"""
    
    # UK-focused subreddits for finance and property
    UK_SUBREDDITS = [
        "UKPersonalFinance",
        "UKProperty",
        "UKInvesting",
        "Accounting",
        "SmallBusiness",
        "Entrepreneur",
        "LegalAdviceUK",
        "AskUK",
        "HousingUK",
        "UKJobs",
        "UKFIRE",
        "UKRealEstate"
    ]
    
    def __init__(self):
        self.reddit = praw.Reddit(
            client_id=os.getenv("REDDIT_CLIENT_ID"),
            client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
            user_agent=os.getenv("REDDIT_USER_AGENT", "ProspectMatcherUK/1.0")
        )
        self.question_detector = QuestionDetector()
        self.rate_limit_delay = 1.0  # 60 requests per minute = 1 per second
    
    def search_prospects(
        self,
        keywords: List[str],
        country_filter: Optional[str] = None,
        max_results: int = 100,
        prioritize_questions: bool = True
    ) -> List[ProspectProfile]:
        """
        Search for prospects on Reddit matching keywords.
        
        Args:
            keywords: List of keywords to search for
            country_filter: Country filter (e.g., "UK")
            max_results: Maximum number of profiles to return
            prioritize_questions: Whether to prioritize question posts
        
        Returns:
            List of ProspectProfile objects
        """
        profiles = []
        subreddits_to_search = self.UK_SUBREDDITS if country_filter == "UK" else []
        
        # If no specific subreddits, search general ones
        if not subreddits_to_search:
            subreddits_to_search = ["Entrepreneur", "startups", "smallbusiness", "SaaS"]
        
        for keyword in keywords:
            for subreddit_name in subreddits_to_search:
                try:
                    subreddit = self.reddit.subreddit(subreddit_name)
                    
                    # Search for posts matching keyword
                    posts = list(subreddit.search(
                        keyword,
                        sort="hot",
                        time_filter="week",
                        limit=25
                    ))
                    
                    # Prioritize question posts if requested
                    if prioritize_questions:
                        posts = self._prioritize_question_posts(posts)
                    
                    for submission in posts[:max_results // len(keywords)]:
                        if len(profiles) >= max_results:
                            break
                        
                        # Extract profile from post author
                        profile = self._extract_profile_from_post(submission, keyword, country_filter)
                        if profile:
                            profiles.append(profile)
                    
                except Exception as e:
                    print(f"Error searching r/{subreddit_name} for '{keyword}': {str(e)}")
                    continue
        
        return profiles[:max_results]
    
    def _prioritize_question_posts(self, posts: List) -> List:
        """Prioritize posts that contain questions"""
        posts_with_priority = []
        
        for post in posts:
            if post.stickied:
                continue
            
            title = post.title
            content = post.selftext[:500] if post.selftext else ""
            combined = f"{title} {content}"
            
            is_question = self.question_detector.is_question_post(title, content)
            has_low_comments = post.num_comments < 10  # Unanswered questions
            
            priority = 0
            if is_question:
                priority += 10
            if has_low_comments:
                priority += 5
            if "?" in title:
                priority += 3
            
            posts_with_priority.append((priority, post))
        
        # Sort by priority (highest first)
        posts_with_priority.sort(key=lambda x: x[0], reverse=True)
        return [post for _, post in posts_with_priority]
    
    def _extract_profile_from_post(
        self,
        submission,
        keyword: str,
        country_filter: Optional[str]
    ) -> Optional[ProspectProfile]:
        """Extract prospect profile from Reddit post"""
        try:
            author = submission.author
            if not author or author.name == "[deleted]":
                return None
            
            # Check country filter if specified
            if country_filter and country_filter.upper() == "UK":
                # Basic UK detection (can be enhanced)
                location_text = f"{submission.title} {submission.selftext}".lower()
                uk_indicators = ["uk", "united kingdom", "britain", "england", "scotland", "wales"]
                if not any(indicator in location_text for indicator in uk_indicators):
                    # Still include if in UK subreddit
                    if submission.subreddit.display_name not in [s.lower() for s in self.UK_SUBREDDITS]:
                        return None
            
            # Get author profile info
            try:
                author_info = self.reddit.redditor(author.name)
                account_created = datetime.fromtimestamp(author_info.created_utc)
                account_age_days = (datetime.now() - account_created).days
            except:
                account_age_days = None
            
            # Extract content sample
            content_samples = []
            if submission.selftext:
                content_samples.append(ContentSample(
                    text=submission.selftext[:500],
                    date=datetime.fromtimestamp(submission.created_utc).isoformat(),
                    url=f"https://reddit.com{submission.permalink}",
                    engagement=submission.score
                ))
            
            # Build bio from available info
            bio_parts = []
            if submission.title:
                bio_parts.append(submission.title)
            if submission.selftext:
                bio_parts.append(submission.selftext[:200])
            
            bio = " | ".join(bio_parts) if bio_parts else None
            
            profile = ProspectProfile(
                name=author.name,
                username=author.name,
                profile_url=f"https://reddit.com/user/{author.name}",
                platform=Platform.REDDIT,
                bio=bio,
                karma_score=author_info.link_karma + author_info.comment_karma if hasattr(author_info, 'link_karma') else 0,
                account_age_days=account_age_days,
                recent_content_sample=content_samples,
                country_filter=country_filter,
                data_source_run_id=f"reddit_{submission.id}"
            )
            
            return profile
            
        except Exception as e:
            print(f"Error extracting profile from post {submission.id}: {str(e)}")
            return None
    
    def get_user_profile(self, username: str) -> Optional[ProspectProfile]:
        """
        Get full profile information for a Reddit user.
        
        Args:
            username: Reddit username
        
        Returns:
            ProspectProfile or None
        """
        try:
            user = self.reddit.redditor(username)
            
            # Get recent posts
            recent_posts = []
            for submission in user.submissions.new(limit=10):
                recent_posts.append(ContentSample(
                    text=f"{submission.title} {submission.selftext[:200]}" if submission.selftext else submission.title,
                    date=datetime.fromtimestamp(submission.created_utc).isoformat(),
                    url=f"https://reddit.com{submission.permalink}",
                    engagement=submission.score
                ))
            
            account_created = datetime.fromtimestamp(user.created_utc)
            account_age_days = (datetime.now() - account_created).days
            
            profile = ProspectProfile(
                name=user.name,
                username=user.name,
                profile_url=f"https://reddit.com/user/{user.name}",
                platform=Platform.REDDIT,
                karma_score=user.link_karma + user.comment_karma,
                account_age_days=account_age_days,
                recent_content_sample=recent_posts
            )
            
            return profile
            
        except Exception as e:
            print(f"Error getting Reddit profile for {username}: {str(e)}")
            return None

