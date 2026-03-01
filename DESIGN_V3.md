# Suryanshtify v3.0 - Design Document

## Vision
Transform Suryanshtify from a personal music player into a music sharing platform where you can:
- Upload your recordings directly from the app
- Share your music with listeners
- Track who's listening to your songs
- Organize music into playlists (Your Recordings vs Other Songs)

---

## Core Features

### 1. Authentication System
**Goal**: Know who's listening to your music

**Implementation**:
- Simple email/password auth using Supabase Auth
- Two user roles:
  - **Admin** (you): Can upload songs, see analytics
  - **Listener**: Can only listen to songs
- No social login needed (keep it simple)

**Database Changes**:
```sql
-- Supabase Auth handles users table automatically
-- We just need to link our existing data

ALTER TABLE songs ADD COLUMN uploaded_by UUID REFERENCES auth.users(id);
ALTER TABLE listen_history ADD COLUMN user_id UUID REFERENCES auth.users(id);

-- New table for user profiles
CREATE TABLE user_profiles (
  id UUID PRIMARY KEY REFERENCES auth.users(id),
  email TEXT,
  display_name TEXT,
  role TEXT DEFAULT 'listener', -- 'admin' or 'listener'
  created_at TIMESTAMP DEFAULT NOW()
);
```

### 2. Upload Feature (Admin Only)
**Goal**: Upload songs directly from the app

**Flow**:
1. Admin opens "Upload" tab
2. Selects audio file (MP3/AAC/WAV)
3. Fills metadata: Title, Artist, Album (optional)
4. Uploads to Supabase Storage
5. Backend extracts embeddings automatically
6. Song appears in "Your Recordings" playlist

**Implementation**:
- Flutter: `file_picker` package for file selection
- Upload directly to Supabase Storage from app
- Backend webhook/trigger to process new uploads
- Progress indicator during upload

**API Endpoints**:
```
POST /admin/upload
  - Multipart form data
  - Returns: song_id, processing_status

GET /admin/songs
  - Returns: All songs uploaded by admin
```

### 3. Playlist System
**Goal**: Separate "Your Recordings" from "Other Songs"

**Database Changes**:
```sql
CREATE TABLE playlists (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  name TEXT NOT NULL,
  description TEXT,
  owner_id UUID REFERENCES auth.users(id),
  is_system BOOLEAN DEFAULT false, -- for "Your Recordings"
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE playlist_songs (
  playlist_id UUID REFERENCES playlists(id),
  song_id UUID REFERENCES songs(id),
  position INTEGER,
  added_at TIMESTAMP DEFAULT NOW(),
  PRIMARY KEY (playlist_id, song_id)
);

-- Auto-create system playlists
INSERT INTO playlists (name, is_system, owner_id) VALUES
  ('Your Recordings', true, '<admin_user_id>'),
  ('All Songs', true, '<admin_user_id>');
```

**UI**:
- Tab 1: "Your Recordings" (admin's uploads)
- Tab 2: "All Songs" (everything else)
- Tab 3: "Recommendations" (existing hybrid engine)

### 4. Analytics Dashboard (Admin Only)
**Goal**: See who's listening to your music

**Metrics**:
- Total listeners (unique users)
- Most played songs
- Recent listeners
- Play count per song
- Listener activity timeline

**API Endpoints**:
```
GET /admin/analytics/overview
  - Returns: total_listeners, total_plays, top_songs

GET /admin/analytics/listeners
  - Returns: List of users with play counts

GET /admin/analytics/song/{song_id}
  - Returns: Detailed stats for a specific song
```

---

## UI/UX Design

### Navigation Structure
```
Bottom Navigation (4 tabs):
├── Home (All Songs)
├── Your Recordings (Admin uploads only)
├── Recommendations
└── Profile
    ├── If Admin: Upload, Analytics, Settings
    └── If Listener: Settings, Logout
```

### Screens

#### 1. Login/Register Screen
- Email + Password
- "Login" / "Register" toggle
- Simple, clean design
- Auto-login if token exists

#### 2. Home Screen (All Songs)
- Existing infinite scroll list
- Search bar
- Player bar at bottom

#### 3. Your Recordings Screen (Admin Only)
- Same layout as Home
- Shows only admin's uploads
- Floating Action Button: "+" to upload
- Each song shows play count

#### 4. Upload Screen (Admin Only)
- File picker button
- Form fields: Title, Artist, Album
- Upload progress bar
- "Upload" button

#### 5. Profile Screen
**Admin View**:
- Display name
- "Upload Song" button
- "Analytics" button
- "Logout" button

**Listener View**:
- Display name
- "Logout" button

#### 6. Analytics Screen (Admin Only)
- Cards showing:
  - Total Listeners
  - Total Plays
  - Most Popular Song
- List of recent listeners
- Song-wise play counts

---

## Technical Architecture

### Frontend (Flutter)
```
lib/
├── screens/
│   ├── auth/
│   │   ├── login_screen.dart
│   │   └── register_screen.dart
│   ├── home_screen.dart (existing)
│   ├── recordings_screen.dart (new)
│   ├── upload_screen.dart (new - admin only)
│   ├── profile_screen.dart (new)
│   └── analytics_screen.dart (new - admin only)
├── providers/
│   ├── auth_provider.dart (new)
│   ├── music_provider.dart (existing)
│   ├── player_provider.dart (existing)
│   ├── playlist_provider.dart (new)
│   └── analytics_provider.dart (new)
├── services/
│   ├── auth_service.dart (new)
│   ├── api_service.dart (existing)
│   └── upload_service.dart (new)
└── models/
    ├── user.dart (new)
    ├── playlist.dart (new)
    └── analytics.dart (new)
```

### Backend (FastAPI)
```
music_backend/
├── routes/
│   ├── auth.py (new)
│   ├── admin.py (new - upload, analytics)
│   ├── playlists.py (new)
│   ├── songs.py (existing)
│   └── recommendations.py (existing)
├── services/
│   ├── auth_service.py (new)
│   ├── upload_processor.py (new)
│   ├── analytics_service.py (new)
│   └── ... (existing services)
└── middleware/
    └── auth_middleware.py (new - JWT verification)
```

### Database Schema Summary
```
auth.users (Supabase managed)
├── id (UUID)
├── email
└── encrypted_password

user_profiles
├── id → auth.users(id)
├── display_name
└── role (admin/listener)

songs (existing + new column)
├── ... (existing columns)
└── uploaded_by → auth.users(id)

playlists
├── id
├── name
├── owner_id → auth.users(id)
└── is_system

playlist_songs
├── playlist_id → playlists(id)
├── song_id → songs(id)
└── position

listen_history (existing + new column)
├── ... (existing columns)
└── user_id → auth.users(id)
```

---

## Implementation Plan

### Phase 1: Authentication (Day 1)
1. Setup Supabase Auth
2. Create user_profiles table
3. Build login/register screens
4. Implement auth_provider and auth_service
5. Add JWT middleware to backend
6. Update existing APIs to use authenticated user_id

### Phase 2: Playlist System (Day 2)
1. Create playlists and playlist_songs tables
2. Build playlist_provider
3. Create "Your Recordings" screen
4. Update home screen to show "All Songs"
5. Add bottom navigation

### Phase 3: Upload Feature (Day 3)
1. Build upload_screen (admin only)
2. Implement upload_service
3. Create backend upload endpoint
4. Add file processing (extract embeddings)
5. Auto-add to "Your Recordings" playlist

### Phase 4: Analytics (Day 4)
1. Create analytics_service
2. Build analytics_screen (admin only)
3. Add analytics endpoints
4. Show listener stats
5. Show song-wise play counts

### Phase 5: Polish & Deploy (Day 5)
1. Add role-based UI (show/hide admin features)
2. Improve error handling
3. Add loading states
4. Test end-to-end
5. Deploy to Render

---

## Key Optimizations

### 1. Minimal Auth
- Use Supabase Auth (no custom implementation)
- JWT tokens for API authentication
- Simple email/password (no OAuth complexity)

### 2. Direct Upload
- Upload directly to Supabase Storage from Flutter
- Backend processes asynchronously
- No need for temporary storage

### 3. Lazy Loading Analytics
- Analytics calculated on-demand
- Cache results for 5 minutes
- Don't slow down music playback

### 4. Role-Based UI
- Single codebase
- Show/hide features based on user role
- Admin sees upload + analytics
- Listeners see only playback

### 5. Reuse Existing Code
- Keep existing player, recommendations
- Add new features on top
- Don't break what works

---

## Security Considerations

1. **Upload Validation**:
   - File type check (audio only)
   - File size limit (50MB max)
   - Admin role verification

2. **API Protection**:
   - All endpoints require JWT token
   - Admin endpoints check role
   - Rate limiting on uploads

3. **Storage Security**:
   - Supabase RLS policies
   - Only admin can upload
   - Everyone can read (public bucket)

---

## Cost Impact

**Current**: $0/month

**After v3.0**: Still $0/month
- Supabase Auth: Free (50,000 users)
- Storage: Free tier (1GB)
- Bandwidth: Free tier (2GB)
- Render: Free tier (unchanged)

---

## Success Metrics

1. You can upload songs from the app ✓
2. Songs auto-process and appear in playlists ✓
3. You can see who's listening ✓
4. Listeners can register and listen ✓
5. "Your Recordings" playlist works ✓

---

## Next Steps

1. Review this design
2. Confirm features/changes
3. Start Phase 1 implementation

**Estimated Time**: 3-5 days for full implementation

---

**Ready to build? Let me know if you want to adjust anything in the design!**
