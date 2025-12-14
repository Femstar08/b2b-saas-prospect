"""
Reddit crawler for fetching posts and comments from specified subreddits.
"""
import os
import praw
from typing import List, Dict, Any
from datetime import datetime
from database.models import RedditPost


class RedditCrawler:
    """Crawler for fetching Reddit content"""
    
    def __init__(self):
        self.reddit = praw.Reddit(
            client_id=os.getenv("REDDIT_CLIENT_ID"),
            client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
            user_agent=os.getenv("REDDIT_USER_AGENT", "RedditB2BScout/1.0")
        )
    
    def fetch_posts(
        self,
        subreddits: List[str],
        limit: int = 10,
        sort: str = "hot",
        time_filter: str = "week"
    ) -> List[RedditPost]:
        """
        Fetch posts from specified subreddits.
        
        Args:
            subreddits: List of subreddit names (without r/)
            limit: Number of posts per subreddit
            sort: Sort method (hot, new, top, rising)
            time_filter: Time filter for 'top' sort (all, year, month, week, day, hour)
        
        Returns:
            List of RedditPost objects
        """
        posts = []
        
        for subreddit_name in subreddits:
            try:
                subreddit = self.reddit.subreddit(subreddit_name)
                
                # Get posts based on sort method
                if sort == "hot":
                    submissions = subreddit.hot(limit=limit)
                elif sort == "new":
                    submissions = subreddit.new(limit=limit)
                elif sort == "top":
                    submissions = subreddit.top(limit=limit, time_filter=time_filter)
                elif sort == "rising":
                    submissions = subreddit.rising(limit=limit)
                else:
                    submissions = subreddit.hot(limit=limit)
                
                for submission in submissions:
                    # Skip stickied posts
                    if submission.stickied:
                        continue
                    
                    # Get post content (selftext or URL)
                    content = submission.selftext if submission.selftext else submission.url
                    
                    post = RedditPost(
                        post_id=submission.id,
                        title=submission.title,
                        content=content[:5000],  # Limit content length
                        author=str(submission.author) if submission.author else "[deleted]",
                        subreddit=subreddit_name,
                        url=submission.url,
                        score=submission.score,
                        num_comments=submission.num_comments,
                        created_utc=submission.created_utc,
                        permalink=f"https://reddit.com{submission.permalink}"
                    )
                    posts.append(post)
                    
            except Exception as e:
                print(f"Error fetching from r/{subreddit_name}: {str(e)}")
                continue
        
        return posts
    
    def fetch_post_with_comments(self, post_id: str) -> Dict[str, Any]:
        """
        Fetch a specific post with its top comments.
        
        Args:
            post_id: Reddit post ID
        
        Returns:
            Dictionary with post and comments
        """
        try:
            submission = self.reddit.submission(id=post_id)
            submission.comments.replace_more(limit=0)
            
            comments = []
            for comment in submission.comments.list()[:10]:  # Top 10 comments
                if hasattr(comment, 'body'):
                    comments.append({
                        'body': comment.body[:1000],  # Limit comment length
                        'score': comment.score,
                        'author': str(comment.author) if comment.author else "[deleted]"
                    })
            
            return {
                'post': submission,
                'comments': comments
            }
        except Exception as e:
            print(f"Error fetching post {post_id}: {str(e)}")
            return {'post': None, 'comments': []}

