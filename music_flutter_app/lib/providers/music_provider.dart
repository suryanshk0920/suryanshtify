import 'package:flutter/foundation.dart';
import '../models/song.dart';
import '../services/api_service.dart';

class MusicProvider with ChangeNotifier {
  final _apiService = ApiService();
  
  List<Song> _songs = [];
  List<Recommendation> _recommendations = [];
  bool _isLoading = false;
  bool _hasMore = true;
  int _currentPage = 1;
  String? _searchQuery;
  
  List<Song> get songs => _songs;
  List<Recommendation> get recommendations => _recommendations;
  bool get isLoading => _isLoading;
  bool get hasMore => _hasMore;

  // Load songs with pagination
  Future<void> loadSongs({bool refresh = false}) async {
    if (_isLoading) return;
    
    if (refresh) {
      _currentPage = 1;
      _songs = [];
      _hasMore = true;
    }
    
    _isLoading = true;
    notifyListeners();

    try {
      final result = await _apiService.getSongs(
        page: _currentPage,
        pageSize: 20,
        query: _searchQuery,
      );

      final newSongs = result['songs'] as List<Song>;
      
      if (refresh) {
        _songs = newSongs;
      } else {
        _songs.addAll(newSongs);
      }
      
      _hasMore = newSongs.length == 20;
      _currentPage++;
    } catch (e) {
      debugPrint('Error loading songs: $e');
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  // Search songs
  Future<void> searchSongs(String query) async {
    _searchQuery = query.isEmpty ? null : query;
    await loadSongs(refresh: true);
  }

  // Load recommendations
  Future<void> loadRecommendations() async {
    try {
      _recommendations = await _apiService.getRecommendations(limit: 20);
      notifyListeners();
    } catch (e) {
      debugPrint('Error loading recommendations: $e');
    }
  }

  // Get song detail with streaming URL
  Future<Song> getSongDetail(String songId) async {
    return await _apiService.getSongDetail(songId);
  }
}
