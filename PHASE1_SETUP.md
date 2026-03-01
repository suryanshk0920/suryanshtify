# Phase 1: Authentication - Setup Guide

## Backend Setup

### 1. Run Database Migration

Go to Supabase Dashboard → SQL Editor and run:
```sql
-- Copy and paste the entire content from:
music_backend/migrations/002_add_auth.sql
```

This creates:
- `user_profiles` table
- Auth trigger to auto-create profiles
- RLS policies
- Adds `uploaded_by` column to songs

### 2. Create Your Admin Account

After running the migration, you need to create your admin account. You have two options:

#### Option A: Via API (Recommended)
Once the backend is running, use this curl command:

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "your-email@example.com",
    "password": "your-password",
    "display_name": "Your Name",
    "role": "admin"
  }'
```

#### Option B: Via Supabase Dashboard
1. Go to Supabase Dashboard → Authentication → Users
2. Click "Add User" → "Create new user"
3. Enter email and password
4. After creating, go to SQL Editor and run:
```sql
UPDATE user_profiles 
SET role = 'admin' 
WHERE email = 'your-email@example.com';
```

### 3. Update Existing Songs (Optional)

If you have existing songs, link them to your admin account:

```sql
-- First, get your user ID
SELECT id FROM user_profiles WHERE role = 'admin';

-- Then update songs
UPDATE songs 
SET uploaded_by = '<your-admin-user-id>' 
WHERE uploaded_by IS NULL;
```

### 4. Start Backend

```bash
cd music_backend
python main.py
```

Backend will now have auth endpoints at:
- POST `/auth/register` - Register new user
- POST `/auth/login` - Login
- GET `/auth/me` - Get current user
- PUT `/auth/profile` - Update profile
- POST `/auth/refresh` - Refresh token

## Flutter Setup

### 1. Install Dependencies

```bash
cd music_flutter_app
flutter pub get
```

This installs:
- `supabase_flutter` - Supabase client
- Auth models and services

### 2. Update Supabase Config (if needed)

The app uses your existing backend API. No additional config needed!

### 3. Run the App

```bash
flutter run
```

## Testing Phase 1

### Test Flow:

1. **App Opens** → Shows Login Screen
2. **Click "Register"** → Create a listener account
   - Email: test@example.com
   - Password: test123
   - Name: Test User
3. **After Registration** → Auto-login → Home Screen
4. **Click Profile Icon** (top right) → See profile
5. **Logout** → Back to Login Screen
6. **Login Again** → Works!

### Test Admin Features:

1. Create admin account (via curl or Supabase)
2. Login with admin credentials
3. Profile screen shows "Upload Song" and "Analytics" options
4. These are placeholders for Phase 3 & 4

## What Works Now:

✅ User registration (listener role by default)
✅ Login/Logout
✅ JWT token authentication
✅ Profile screen with user info
✅ Role-based UI (admin sees extra options)
✅ Auto-login on app restart
✅ Secure token storage

## What's Coming Next:

Phase 2: Playlist System
- "Your Recordings" playlist
- "All Songs" playlist
- Bottom navigation with tabs

Phase 3: Upload Feature
- Admin can upload songs from app
- Auto-processing and embedding extraction

Phase 4: Analytics
- See who's listening
- Play counts
- Listener stats

## Troubleshooting

### "Invalid credentials" error
- Check email/password are correct
- Verify user exists in Supabase Auth

### "Token verification failed"
- Backend might not be running
- Check SUPABASE_URL and keys in .env

### App shows login screen after registration
- Check backend logs for errors
- Verify migration ran successfully
- Check user_profiles table has the user

### "Relation does not exist" error
- Run the migration in Supabase SQL Editor
- Make sure you're in the correct project

## API Testing

Test auth endpoints directly:

```bash
# Register
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "test123",
    "display_name": "Test User",
    "role": "listener"
  }'

# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "test123"
  }'

# Get current user (use token from login response)
curl -X GET http://localhost:8000/auth/me \
  -H "Authorization: Bearer <your-access-token>"
```

---

**Phase 1 Complete! 🎉**

You now have a fully functional authentication system. Users can register, login, and access the app. Ready for Phase 2?
