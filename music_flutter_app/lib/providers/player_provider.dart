import 'package:flutter/foundation.dart';
import 'package:just_audio/just_audio.dart' as ja;
import 'package:audio_session/audio_session.dart';
import '../models/song.dart';
import '../services/api_service.dart';

enum PlayerLoadingState { idle, loading, playing, paused, error }

class PlayerProvider with ChangeNotifier {
  final _player = ja.AudioPlayer();
  final _preloadPlayer = ja.AudioPlayer(); // Separate player for preloading
  final _apiService = ApiService();
  final Map<String, String> _urlCache = {}; // Cache streaming URLs
  
  Song? _currentSong;
  Song? _preloadedSong;
  List<Song> _queue = [];
  int _currentIndex = 0;
  DateTime? _playStartTime;
  PlayerLoadingState _playerState = PlayerLoadingState.idle;
  String? _errorMessage;
  bool _isPreloading = false;
  
  Song? get currentSong => _currentSong;
  List<Song> get queue => _queue;
  bool get isPlaying => _player.playing;
  Duration get position => _player.position;
  Duration get duration => _player.duration ?? Duration.zero;
  Stream<ja.PlayerState> get playerStateStream => _player.playerStateStream;
  Stream<Duration> get positionStream => _player.positionStream;
  PlayerLoadingState get playerState => _playerState;
  String? get errorMessage => _errorMessage;

  PlayerProvider() {
    _setupPlayer();
    _initAudioSession();
  }

  Future<void> _initAudioSession() async {
    try {
      final session = await AudioSession.instance;
      await session.configure(const AudioSessionConfiguration.music());
    } catch (e) {
      debugPrint('Error initializing audio session: $e');
    }
  }

  void _setupPlayer() {
    // Listen to player state changes
    _player.playerStateStream.listen((state) {
      // Update loading state based on actual playback state
      if (state.playing) {
        _playerState = PlayerLoadingState.playing;
        notifyListeners();
      } else if (state.processingState == ja.ProcessingState.loading || 
                 state.processingState == ja.ProcessingState.buffering) {
        _playerState = PlayerLoadingState.loading;
        notifyListeners();
      } else if (state.processingState == ja.ProcessingState.completed) {
        _onSongCompleted();
        playNext();
      }
    });
  }

  // Play a song
  Future<void> playSong(Song song, {List<Song>? queue, bool skipRecording = false}) async {
    try {
      _playerState = PlayerLoadingState.loading;
      _errorMessage = null;
      notifyListeners();

      // Record previous song completion if exists (only if not skipping)
      if (_currentSong != null && !skipRecording) {
        _recordCompletion(completed: false); // Don't await, fire and forget
      }

      _currentSong = song;
      _playStartTime = DateTime.now();
      
      if (queue != null) {
        _queue = queue;
        _currentIndex = queue.indexWhere((s) => s.id == song.id);
      }

      // Get streaming URL
      String streamingUrl;
      if (_urlCache.containsKey(song.id)) {
        streamingUrl = _urlCache[song.id]!;
      } else {
        final songDetail = await _apiService.getSongDetail(song.id);
        streamingUrl = songDetail.streamingUrl!;
        _urlCache[song.id] = streamingUrl;
      }
      
      // Create audio source
      final audioSource = ja.AudioSource.uri(
        Uri.parse(streamingUrl),
        tag: {
          'id': song.id,
          'title': song.title,
          'artist': song.artist,
        },
      );
      
      // Set audio source (this replaces current song)
      await _player.setAudioSource(audioSource);
      await _player.play();
      
      // Record listen start (fire and forget)
      if (!skipRecording) {
        _apiService.recordListenStart(song.id);
      }
      
      _playerState = PlayerLoadingState.playing;
      notifyListeners();
      
      // Preload next song in background
      _preloadNextSong();
      
    } catch (e) {
      debugPrint('Error playing song: $e');
      _playerState = PlayerLoadingState.error;
      _errorMessage = 'Failed to play song';
      notifyListeners();
    }
  }

  // Preload the next song in the queue
  Future<void> _preloadNextSong() async {
    if (_isPreloading || _queue.isEmpty || _currentIndex >= _queue.length - 1) {
      return;
    }
    
    _isPreloading = true;
    
    try {
      final nextSong = _queue[_currentIndex + 1];
      
      // Skip if already preloaded
      if (_preloadedSong?.id == nextSong.id) {
        _isPreloading = false;
        return;
      }
      
      // Get streaming URL
      String streamingUrl;
      if (_urlCache.containsKey(nextSong.id)) {
        streamingUrl = _urlCache[nextSong.id]!;
      } else {
        final songDetail = await _apiService.getSongDetail(nextSong.id);
        streamingUrl = songDetail.streamingUrl!;
        _urlCache[nextSong.id] = streamingUrl;
      }
      
      // Actually load the audio in the preload player (this buffers it)
      final audioSource = ja.AudioSource.uri(
        Uri.parse(streamingUrl),
        tag: {
          'id': nextSong.id,
          'title': nextSong.title,
          'artist': nextSong.artist,
        },
      );
      
      await _preloadPlayer.setAudioSource(audioSource);
      _preloadedSong = nextSong;
      
    } catch (e) {
      // Silent fail for preloading
    } finally {
      _isPreloading = false;
    }
  }

  // Play/Pause toggle
  Future<void> togglePlayPause() async {
    if (_player.playing) {
      await _player.pause();
      _playerState = PlayerLoadingState.paused;
    } else {
      await _player.play();
      _playerState = PlayerLoadingState.playing;
    }
    notifyListeners();
  }

  // Seek
  Future<void> seek(Duration position) async {
    await _player.seek(position);
  }

  // Play next
  Future<void> playNext() async {
    if (_queue.isEmpty || _currentIndex >= _queue.length - 1) return;
    
    // Increment index
    _currentIndex++;
    final nextSong = _queue[_currentIndex];
    
    // Update UI immediately
    _currentSong = nextSong;
    _playerState = PlayerLoadingState.loading;
    notifyListeners();
    
    // Load and play (don't update index again)
    try {
      _playStartTime = DateTime.now();
      
      // Get streaming URL
      String streamingUrl;
      if (_urlCache.containsKey(nextSong.id)) {
        streamingUrl = _urlCache[nextSong.id]!;
      } else {
        final songDetail = await _apiService.getSongDetail(nextSong.id);
        streamingUrl = songDetail.streamingUrl!;
        _urlCache[nextSong.id] = streamingUrl;
      }
      
      // Create and set audio source
      final audioSource = ja.AudioSource.uri(
        Uri.parse(streamingUrl),
        tag: {
          'id': nextSong.id,
          'title': nextSong.title,
          'artist': nextSong.artist,
        },
      );
      
      await _player.setAudioSource(audioSource);
      await _player.play();
      
      _apiService.recordListenStart(nextSong.id);
      
      _playerState = PlayerLoadingState.playing;
      notifyListeners();
      
      _preloadNextSong();
    } catch (e) {
      debugPrint('Error playing next song: $e');
      _playerState = PlayerLoadingState.error;
      notifyListeners();
    }
  }

  // Play previous
  Future<void> playPrevious() async {
    if (_queue.isEmpty || _currentIndex <= 0) return;
    
    // Decrement index
    _currentIndex--;
    final prevSong = _queue[_currentIndex];
    
    // Update UI immediately
    _currentSong = prevSong;
    _playerState = PlayerLoadingState.loading;
    notifyListeners();
    
    // Load and play (don't update index again)
    try {
      _playStartTime = DateTime.now();
      
      // Get streaming URL
      String streamingUrl;
      if (_urlCache.containsKey(prevSong.id)) {
        streamingUrl = _urlCache[prevSong.id]!;
      } else {
        final songDetail = await _apiService.getSongDetail(prevSong.id);
        streamingUrl = songDetail.streamingUrl!;
        _urlCache[prevSong.id] = streamingUrl;
      }
      
      // Create and set audio source
      final audioSource = ja.AudioSource.uri(
        Uri.parse(streamingUrl),
        tag: {
          'id': prevSong.id,
          'title': prevSong.title,
          'artist': prevSong.artist,
        },
      );
      
      await _player.setAudioSource(audioSource);
      await _player.play();
      
      _apiService.recordListenStart(prevSong.id);
      
      _playerState = PlayerLoadingState.playing;
      notifyListeners();
      
      _preloadNextSong();
    } catch (e) {
      debugPrint('Error playing previous song: $e');
      _playerState = PlayerLoadingState.error;
      notifyListeners();
    }
  }

  // Stop
  Future<void> stop() async {
    if (_currentSong != null) {
      await _recordCompletion(completed: false);
    }
    
    await _player.stop();
    _currentSong = null;
    _playStartTime = null;
    _playerState = PlayerLoadingState.idle;
    notifyListeners();
  }

  // Clear cache
  void clearCache() {
    _urlCache.clear();
    _preloadedSong = null;
    debugPrint('Audio cache cleared');
  }

  void _onSongCompleted() {
    _recordCompletion(completed: true);
  }

  Future<void> _recordCompletion({required bool completed}) async {
    if (_currentSong == null || _playStartTime == null) return;
    
    final listenedSeconds = DateTime.now().difference(_playStartTime!).inSeconds;
    
    try {
      await _apiService.recordListenComplete(
        songId: _currentSong!.id,
        listenedSeconds: listenedSeconds,
        completed: completed,
      );
    } catch (e) {
      debugPrint('Error recording completion: $e');
    }
  }

  @override
  void dispose() {
    _player.dispose();
    _preloadPlayer.dispose();
    _urlCache.clear();
    _preloadedSong = null;
    super.dispose();
  }
}
