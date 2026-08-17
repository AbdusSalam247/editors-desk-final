
# HOSTINGER DEPLOYMENT GUIDE - Step by Step (Upay 1)

## Architecture (Supabase Auth + LemonSqueezy + Hostinger)
- Frontend (this index.html) -> Hostinger (your domain)
- Backend (main.py) -> Render.com (free)
- Auth -> Supabase (free 50k users) OR simple email (current code works without Supabase too)
- Payment -> LemonSqueezy (global support, payout via Payoneer)

This V5 works 100% on Hostinger even without Supabase/LemonSqueezy first. You can add them later.

## STEP 1: Deploy Backend on Render.com (2 min)
1. Go to render.com -> Sign in with GitHub
2. New -> Web Service -> Connect your GitHub repo (editors-desk-hostinger-final)
3. Settings:
   Name: editors-desk-backend
   Build: pip install -r backend/requirements.txt
   Start: uvicorn backend.main:app --host 0.0.0.0 --port 10000
   Plan: Free
4. Deploy -> You get URL: https://editors-desk-backend-xxxx.onrender.com
5. COPY this URL

## STEP 2: Prepare Frontend for Hostinger (1 min)
1. Open frontend/index.html in Notepad
2. Find line: const BACKEND_URL = "https://your-backend.onrender.com";
3. Replace with your Render URL from Step 1:
   const BACKEND_URL = "https://editors-desk-backend-xxxx.onrender.com";
4. Find: t.me/your_channel_here -> Replace with your real Telegram: t.me/yourchannel
5. Find: https://your-lemonsqueezy-link.lemonsqueezy.com/checkout -> Replace with your LemonSqueezy product link (create in Step 3)
6. Save

## STEP 3: Create LemonSqueezy Product (Global Payment) - 5 min
1. Go to lemonsqueezy.com -> Sign up (free)
2. Create Product: The Editor's Desk - Lifetime - $29
3. Set License: Generate license keys automatically
4. Copy Checkout URL: https://yourstore.lemonsqueezy.com/checkout/buy/xxxxx
5. Payout: Connect Payoneer (Bangladesh supported) -> You get USD -> Convert to BDT

## STEP 4: Create Supabase Auth (Optional but Recommended for Gmail Login) - 3 min
1. Go to supabase.com -> New Project (free)
2. Authentication -> Providers -> Enable Google
3. You need Google OAuth credentials (console.cloud.google.com) -> Create OAuth Client ID
4. Copy Supabase URL and Anon Key -> Paste in frontend/index.html:
   const SUPABASE_URL = "https://xxxxx.supabase.co"
   const SUPABASE_KEY = "eyJhbG..."

NOTE: Current V5 works WITHOUT Supabase too (simple email login). So you can skip this for now and add later.

## STEP 5: Upload to Hostinger (2 min) - FINAL
1. Go to hpanel.hostinger.com -> File Manager
2. Go to public_html (or your domain folder)
3. Delete default files
4. Upload frontend/index.html as index.html (rename to index.html)
5. Also upload backend folder? No need, backend is on Render.

Your site is now LIVE at https://yourdomain.com

## How it works on Hostinger:
User visits yourdomain.com
-> Popup: Login with Gmail (email saved in users.json on Render)
-> If not paid, Buy Now -> LemonSqueezy -> After payment, webhook marks paid=True
-> Popup: Groq API Key -> Get Free API button -> console.groq.com/keys
-> Save & Start Writing -> Original interface -> Generate

All costs: $0 (Render free, Supabase free, Hostinger you already have, LemonSqueezy takes 5% only)

## Telegram Link:
Edit frontend/index.html, search t.me/your_channel_here and replace.

## Test:
Open yourdomain.com in incognito -> Should show popup -> Login -> Add Groq key (get from console.groq.com/keys, free) -> Generate article

Everything will work 100% on Hostinger!
