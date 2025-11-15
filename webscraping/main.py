from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl
import uvicorn
from apify_client import ApifyClientAsync
import asyncio
from dotenv import load_dotenv
import os
load_dotenv()

app = FastAPI(title="Instagram Comment Scraper API")

TOKEN = os.getenv("APIFY_API_KEY")

# Request model
class InstagramRequest(BaseModel):
    instagramUrl: str
    resultsLimit: int = 100

# Response model
class CommentResponse(BaseModel):
    postId: str
    postUrl: str
    totalComments: int
    userComments: list

async def scrape_instagram_comments(post_url: str, limit: int = 100) -> dict:
    """
    Scrape Instagram comments using Apify
    """
    try:
        # Client initialization
        apify_client = ApifyClientAsync(token=TOKEN)
        actor_client = apify_client.actor('apify/instagram-comment-scraper')

        input_data = {
            'directUrls': [post_url],
            'resultsLimit': limit
        }
        
        # Run the Actor and wait for it to finish
        run_result = await actor_client.call(run_input=input_data, timeout_secs=120)
        
        # Get the dataset ID from the run result
        dataset_id = run_result['defaultDatasetId']
        
        # Fetch the actual comments from the dataset
        dataset_client = apify_client.dataset(dataset_id)
        items = await dataset_client.list_items()
        
        # Extract complete post ID from URL
        post_id = post_url.rstrip('/').split('/p/')[-1] if '/p/' in post_url else 'unknown'
        
        # Structure the response
        response = {
            "postId": post_id,
            "postUrl": post_url,
            "totalComments": len(items.items),
            "userComments": [
                {
                    "userName": item.get('ownerUsername', 'N/A'),
                    "text": item.get('text', 'N/A'),
                    "timeStamp": item.get('timestamp', 'N/A'),
                    "likes": item.get('likesCount', 0)
                }
                for item in items.items
            ]
        }
        
        return response
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error scraping comments: {str(e)}")

@app.get("/")
async def root():
    return {
        "message": "Instagram Comment Scraper API",
        "endpoints": {
            "/scrape": "POST - Scrape Instagram comments",
            "/health": "GET - Health check"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "ok", "message": "API is running"}

@app.post("/scrape", response_model=CommentResponse)
async def scrape_comments(request: InstagramRequest):
    """
    Scrape Instagram comments from a post URL
    
    **Request Body:**
    - instagramUrl: Instagram post URL (e.g., https://www.instagram.com/p/DQ9gAvbEoXK/)
    - resultsLimit: Maximum number of comments to scrape (default: 100)
    
    **Response:**
    - postId: Instagram post ID
    - postUrl: Original post URL
    - totalComments: Number of comments scraped
    - userComments: Array of comment objects
    """
    
    # Validate Instagram URL
    if '/p/' not in request.instagramUrl:
        raise HTTPException(
            status_code=400, 
            detail="Invalid Instagram URL. Must be a post URL containing '/p/'"
        )
    
    # Scrape comments
    result = await scrape_instagram_comments(request.instagramUrl, request.resultsLimit)
    
    return result

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)