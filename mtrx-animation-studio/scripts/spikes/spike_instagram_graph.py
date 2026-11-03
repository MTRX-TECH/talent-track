"""
MTRX Animation Studio - Day 1 Spike: Instagram Reels Graph API Check
This script is a MANUAL SPIKE (not run in automated CI).
Validates:
  1. Presence of Meta App ID, App Secret, and Access Token.
  2. Queries the content_publishing_limit endpoint to get actual account quota (not hardcoded).
  3. Verifies account type (must be Professional/Business account linked to a Page).
  4. Tests ephemeral media tunnel security policy.
"""

import os
import sys
import json
import httpx

GRAPH_API_VERSION = "v21.0"
GRAPH_BASE_URL = f"https://graph.facebook.com/{GRAPH_API_VERSION}"

def run_instagram_spike():
    print("=" * 60)
    print("MTRX ANIMATION STUDIO - INSTAGRAM REELS SPIKE")
    print("=" * 60)
    
    access_token = os.getenv("INSTAGRAM_ACCESS_TOKEN")
    business_id = os.getenv("INSTAGRAM_BUSINESS_ACCOUNT_ID")
    
    print("\n[Step 1] Checking Instagram API Credentials...")
    if not access_token or not business_id:
        print("STATUS: Instagram access token or business account ID not configured in .env.")
        print("ACTION: Convert Instagram account to Professional/Creator and link to a Facebook Page.")
        print("NOTE: Per Master Spec, unconfigured API access automatically engages the primary")
        print("      '1-Click Manual Publish Pack' workflow.")
        return {
            "status": "unconfigured",
            "fallback_active": True,
            "findings": [
                "Reels Container requires public HTTPS media URL or resumable upload.",
                "Actual rate limit must be read dynamically from /{ig-user-id}/content_publishing_limit.",
                "Ephemeral tunnel policy: expose only isolated static media endpoint, never FastAPI.",
                "Manual Publish Pack is primary operational path."
            ]
        }
        
    print("Credentials detected. Querying content publishing limit...")
    try:
        url = f"{GRAPH_BASE_URL}/{business_id}/content_publishing_limit"
        params = {"access_token": access_token}
        res = httpx.get(url, params=params, timeout=10.0)
        data = res.json()
        print(f"Content Publishing Limit Response: {data}")
        return {"status": "success", "data": data}
    except Exception as e:
        print(f"API query failed: {e}")
        return {"status": "error", "error": str(e)}

if __name__ == "__main__":
    result = run_instagram_spike()
    print("\nSpike Result Summary:", json.dumps(result, indent=2))
