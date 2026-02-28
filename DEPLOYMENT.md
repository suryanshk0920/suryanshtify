# Suryanshtify Deployment Guide

## Prerequisites
1. GitHub account
2. Render.com account (free)
3. Supabase account (already set up)

## Step 1: Push Code to GitHub

```bash
# Initialize git (if not already done)
git init
git add .
git commit -m "Initial commit - Suryanshtify v2.0"

# Create a new repository on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/suryanshtify.git
git branch -M main
git push -u origin main
```

## Step 2: Deploy Backend to Render

### Option A: Using render.yaml (Recommended)

1. Go to https://render.com and sign up/login
2. Click "New +" → "Blueprint"
3. Connect your GitHub repository
4. Render will detect `music_backend/render.yaml`
5. Set environment variables:
   - `SUPABASE_URL`: Your Supabase project URL
   - `SUPABASE_ANON_KEY`: Your Supabase anon key
   - `SUPABASE_SERVICE_KEY`: Your Supabase service key
6. Click "Apply"

### Option B: Manual Setup

1. Go to https://render.com
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Configure:
   - **Name**: suryanshtify-backend
   - **Region**: Oregon (or closest to you)
   - **Branch**: main
   - **Root Directory**: music_backend
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - **Plan**: Free

5. Add Environment Variables:
   ```
   SUPABASE_URL=https://your-project.supabase.co
   SUPABASE_ANON_KEY=your-anon-key
   SUPABASE_SERVICE_KEY=your-service-key
   STORAGE_BUCKET_NAME=music
   CORS_ORIGINS=*
   ```

6. Click "Create Web Service"

7. Wait for deployment (5-10 minutes)

8. Copy your backend URL: `https://suryanshtify-backend.onrender.com`

## Step 3: Deploy Flutter Web App to Render

### Option A: Using Static Site

1. Build Flutter web locally:
   ```bash
   cd music_flutter_app
   flutter build web --release
   ```

2. On Render:
   - Click "New +" → "Static Site"
   - Connect your GitHub repository
   - Configure:
     - **Name**: suryanshtify-web
     - **Branch**: main
     - **Root Directory**: music_flutter_app
     - **Build Command**: Leave empty (we'll upload build folder)
     - **Publish Directory**: build/web

3. Deploy

### Option B: Use Netlify for Flutter Web (Better for static sites)

1. Build Flutter web:
   ```bash
   cd music_flutter_app
   flutter build web --release
   ```

2. Install Netlify CLI:
   ```bash
   npm install -g netlify-cli
   ```

3. Deploy:
   ```bash
   cd build/web
   netlify deploy --prod
   ```

4. Follow prompts and get your URL

## Step 4: Update Flutter App Config

1. Edit `music_flutter_app/lib/config/app_config.dart`:

```dart
class AppConfig {
  // Update with your Render backend URL
  static const String _webApiUrl = 'https://suryanshtify-backend.onrender.com';
  static const String _mobileApiUrl = 'https://suryanshtify-backend.onrender.com';
  
  static const String userId = 'user_001';
  
  static String get apiBaseUrl {
    return kIsWeb ? _webApiUrl : _mobileApiUrl;
  }
  
  // ... rest of config
}
```

2. Rebuild and redeploy:
   ```bash
   flutter build web --release
   # Then redeploy to Render/Netlify
   ```

## Step 5: Build Android APK (Optional)

```bash
cd music_flutter_app
flutter build apk --release
```

APK will be at: `build/app/outputs/flutter-apk/app-release.apk`

Upload to Google Drive or distribute directly.

## Important Notes

### Render Free Tier Limitations
- Backend spins down after 15 minutes of inactivity
- First request after spin-down takes 30-60 seconds
- 750 hours/month free (enough for personal use)

### Keep Backend Alive (Optional)
Use a service like UptimeRobot to ping your backend every 14 minutes:
- URL to ping: `https://suryanshtify-backend.onrender.com/songs?page=1&page_size=1`
- Interval: Every 14 minutes

### Supabase Storage
Make sure your Supabase storage bucket is public or has proper CORS settings:

1. Go to Supabase Dashboard → Storage → music bucket
2. Make bucket public OR configure CORS:
   ```json
   [
     {
       "allowedOrigins": ["*"],
       "allowedMethods": ["GET", "HEAD"],
       "allowedHeaders": ["*"],
       "maxAgeSeconds": 3600
     }
   ]
   ```

## Troubleshooting

### Backend won't start
- Check logs in Render dashboard
- Verify all environment variables are set
- Check Python version (should be 3.10+)

### CORS errors
- Update `CORS_ORIGINS` in Render environment variables
- Add your frontend URL: `https://your-app.netlify.app`

### Songs won't play
- Check Supabase storage bucket is public
- Verify signed URLs are working
- Check backend logs for errors

## URLs After Deployment

- **Backend API**: https://suryanshtify-backend.onrender.com
- **Web App**: https://suryanshtify-web.onrender.com (or Netlify URL)
- **API Docs**: https://suryanshtify-backend.onrender.com/docs

## Cost Breakdown

- **Render Backend**: Free (750 hours/month)
- **Render/Netlify Frontend**: Free
- **Supabase**: Free tier (500MB storage, 2GB bandwidth)
- **Total**: $0/month for personal use

## Maintenance

### Update Backend
```bash
git add .
git commit -m "Update backend"
git push
# Render auto-deploys
```

### Update Frontend
```bash
cd music_flutter_app
flutter build web --release
# Redeploy to Render/Netlify
```

### Monitor Usage
- Render Dashboard: Check logs and metrics
- Supabase Dashboard: Check storage and bandwidth usage

---

**You're all set! Your music streaming app is now hosted and accessible from anywhere! 🎵**
