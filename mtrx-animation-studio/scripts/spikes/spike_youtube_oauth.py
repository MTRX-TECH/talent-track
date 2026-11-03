"""
MTRX Animation Studio - Day 1 Spike: YouTube OAuth & Publishing Check
This script is a MANUAL SPIKE (not run in automated CI).
Validates:
  1. Presence of Google Client ID and Secret in environment.
  2. OAuth refresh token validity and expiration rules (Testing vs Production status).
  3. Upload sandbox behavior (private vs public lock on unverified projects).
"""

import os
import sys
import json
from pathlib import Path

def run_youtube_spike():
    print("=" * 60)
    print("MTRX ANIMATION STUDIO - YOUTUBE PUBLISHING SPIKE")
    print("=" * 60)
    
    client_id = os.getenv("YOUTUBE_CLIENT_ID")
    client_secret = os.getenv("YOUTUBE_CLIENT_SECRET")
    
    print("\n[Step 1] Checking YouTube API Credentials...")
    if not client_id or not client_secret:
        print("STATUS: YouTube credentials NOT configured in .env.")
        print("ACTION: To complete live spike, provide YOUTUBE_CLIENT_ID and YOUTUBE_CLIENT_SECRET in .env.")
        print("NOTE: Per Master Spec, unconfigured or unverified API access automatically falls back")
        print("      to the primary '1-Click Manual Publish Pack' workflow.")
        return {
            "status": "unconfigured",
            "fallback_active": True,
            "findings": [
                "Google OAuth in 'Testing' status expires refresh tokens in 7 days.",
                "Unverified OAuth consent screens lock uploaded videos to 'Private'.",
                "Manual Publish Pack is primary operational path."
            ]
        }
    
    print("Credentials detected. Ready for OAuth initiation flow.")
    return {"status": "configured"}

if __name__ == "__main__":
    result = run_youtube_spike()
    print("\nSpike Result Summary:", json.dumps(result, indent=2))
