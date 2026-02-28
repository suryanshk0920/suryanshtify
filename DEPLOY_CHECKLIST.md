# Suryanshtify - Quick Deployment Checklist

## 🚀 Deploy to Render in 10 Minutes

### Step 1: Push to GitHub (2 min)
```bash
git init
git add .
git commit -m "Ready for deployment"
git remote add origin https://github.com/YOUR_USERNAME/suryanshtify.git
git push -u origin main
```

### Step 2: Deploy Backend (3 min)
1. Go to https://render.com → Sign up/Login
2. Click **"New +"** → **"Web Service"**
3. Connect GitHub → Select your repo
4. Configure:
   - **Name**: `suryanshtify-backend`
   - **Root Directory**: `music_backend`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Add Environment Variables (click "Advanced"):
   ```
   SUPABASE_URL=https://czudbiktvtbescukrvep.supabase.co
   SUPABASE_ANON_KEY=<your-anon-key>
   SUPABASE_SERVICE_KEY=<your-service-key>
   STORAGE_BUCKET_NAME=music
   CORS_ORIGINS=*
   ```
6. Click **"Create Web Service"**
7. Wait 5 minutes for deployment
8. **Copy your backend URL**: `https://suryanshtify-backend-XXXX.onrender.com`

### Step 3: Update Flutter Config (1 min)
1. Open `music_flutter_app/lib/config/app_config.dart`
2. Replace both URLs with your Render backend URL:
   ```dart
   return 'https://suryanshtify-backend-XXXX.onrender.com';
   ```
3. Save and commit:
   ```bash
   git add music_flutter_app/lib/config/app_config.dart
   git commit -m "Update backend URL"
   git push
   ```

### Step 4: Deploy Flutter Web (4 min)

#### Option A: Netlify (Recommended - Easier)
```bash
cd music_flutter_app
flutter build web --release
npm install -g netlify-cli
cd build/web
netlify deploy --prod
```
Follow prompts → Get your URL → Done!

#### Option B: Render Static Site
1. Build locally: `flutter build web --release`
2. On Render: **"New +"** → **"Static Site"**
3. Connect repo → Configure:
   - **Root Directory**: `music_flutter_app`
   - **Build Command**: `flutter build web --release`
   - **Publish Directory**: `build/web`
4. Deploy

### Step 5: Build Android APK (Optional - 2 min)
```bash
cd music_flutter_app
flutter build apk --release
```
APK location: `build/app/outputs/flutter-apk/app-release.apk`

---

## ✅ You're Done!

- **Backend**: https://suryanshtify-backend-XXXX.onrender.com
- **Web App**: https://your-app.netlify.app
- **Android**: Share the APK file

## 📱 Access Your App
- **Web**: Open the Netlify URL on any device
- **Mobile**: Install the APK on Android or use the web URL

## ⚠️ Important Notes

1. **First Load Delay**: Render free tier spins down after 15 min of inactivity. First request takes 30-60 seconds.

2. **Keep Backend Alive** (Optional):
   - Use UptimeRobot.com (free)
   - Ping: `https://your-backend.onrender.com/songs?page=1&page_size=1`
   - Every 14 minutes

3. **Supabase Storage**: Make sure your `music` bucket is public:
   - Supabase Dashboard → Storage → music → Make Public

## 🔧 Troubleshooting

**Backend won't start?**
- Check Render logs
- Verify environment variables are set correctly

**CORS errors?**
- Update `CORS_ORIGINS` in Render to include your frontend URL

**Songs won't play?**
- Check Supabase storage bucket is public
- Test a signed URL directly in browser

**App shows "No songs"?**
- Backend might be spinning up (wait 60 seconds)
- Check backend logs in Render dashboard

---

## 💰 Cost: $0/month
- Render Backend: Free (750 hours)
- Netlify Frontend: Free
- Supabase: Free tier

## 🎵 Enjoy your music streaming app from anywhere!
