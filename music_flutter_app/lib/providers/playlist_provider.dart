import 'package:flutter/foundation.dart';
import '../models/playlist.dart';
import '../models/song.dart';
import '../services/api_service.dart';

class PlaylistProvider with ChangeNotifier {
  final ApiService _apiService = ApiService();

  List<Playlist> _playlists = [];
  Map<String, List<Song>> _playlistSongs = {};
  bool _isLoading = false;
  String? _error;

  List<Playlist> get playlists => _playlists;
  bool get isLoading => _isLoading;
  String? get error => _error;

  Playlist? get surysRecordings =>
      _playlists.firstWhere((p) => p.name == "Sury's Recordings",
          orElse: () => _playlists.first);

  Playlist? get allSongs => _playlists.firstWhere((p) => p.name == "All Songs",
      orElse: () => _playlists.last);

  List<Song> getPlaylistSongs(String playlistId) {
    return _playlistSongs[playlistId] ?? [];
  }

  Future<void> loadPlaylists() async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final response = await _apiService.getPlaylists();
      _playlists = (response['playlists'] as List)
          .map((json) => Playlist.fromJson(json))
          .toList();

      _isLoading = false;
      notifyListeners();
    } catch (e) {
      _error = e.toString();
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> loadPlaylistSongs(String playlistId,
      {int page = 1, int pageSize = 20}) async {
    try {
      final response =
          await _apiService.getPlaylistSongs(playlistId, page, pageSize);

      final songs = (response['songs'] as List)
          .map((json) => Song.fromJson(json))
          .toList();

      if (page == 1) {
        _playlistSongs[playlistId] = songs;
      } else {
        _playlistSongs[playlistId] = [
          ...(_playlistSongs[playlistId] ?? []),
          ...songs
        ];
      }

      notifyListeners();
    } catch (e) {
      _error = e.toString();
      notifyListeners();
    }
  }

  void clearError() {
    _error = null;
    notifyListeners();
  }
}
