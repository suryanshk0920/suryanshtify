# Music Streaming Flutter App

High-performance Flutter app for music streaming with hybrid AI recommendations.

## Features

- 🎵 Browse songs with infinite scroll
- 🔍 Search with debounce (500ms)
- 🎧 Audio player with play/pause/seek/next/previous
- 📱 Background playback support
- 🎯 Hybrid AI recommendations
- 📊 Listening behavior tracking
- ⚡ Optimized rendering with Provider state management
- 🎨 Material Design 3

## Setup

1. Install Flutter dependencies:
```bash
cd music_flutter_app
flutter pub get
```

2. Configure API endpoint:
Edit `lib/config/app_config.dart` and set your backend URL:
```dart
static const String apiBaseUrl = 'http://localhost:8000';
```

3. Run the app:

**Web:**
```bash
flutter run -d chrome
```

**Android:**
```bash
flutter run -d android
```

**iOS:**
```bash
flutter run -d ios
```

## Architecture

```
lib/
├── config/
│   └── app_config.dart          # API configuration
├── models/
│   └── song.dart                # Data models
├── providers/
│   ├── music_provider.dart      # Music state management
│   └── player_provider.dart     # Audio player state
├── services/
│   └── api_service.dart         # API client
├── screens/
│   ├── home_screen.dart         # Main screen
│   └── recommendations_screen.dart
├── widgets/
│   ├── song_list.dart           # Infinite scroll list
│   ├── player_bar.dart          # Mini player
│   ├── player_sheet.dart        # Full player
│   └── search_bar.dart          # Debounced search
└── main.dart                    # App entry point
```

## Performance Optimizations

- **Infinite Scroll**: Loads 20 songs at a time
- **Debounced Search**: 500ms delay to reduce API calls
- **Provider State Management**: Efficient rebuilds
- **Memoization**: Song list uses const constructors
- **Stream Builders**: Only rebuild when audio state changes
- **Direct Streaming**: Audio streams directly from Supabase Storage

## API Integration

The app connects to the backend API for:
- GET /songs - Browse with pagination & search
- GET /songs/{id} - Get streaming URL
- GET /recommendations/{user_id} - Get personalized recommendations
- POST /listen/start - Track playback start
- POST /listen/complete - Track playback completion

## Building for Production

**Web:**
```bash
flutter build web --release
```

**Android APK:**
```bash
flutter build apk --release
```

**iOS:**
```bash
flutter build ios --release
```

## Dependencies

- `just_audio` - Audio playback
- `audio_service` - Background playback
- `provider` - State management
- `http` - API client
- `equatable` - Value equality

## TODO

- [ ] Add user authentication
- [ ] Implement offline mode
- [ ] Add playlist support
- [ ] Add favorites/likes
- [ ] Implement queue management UI
- [ ] Add lyrics support
- [ ] Implement crossfade
- [ ] Add equalizer
