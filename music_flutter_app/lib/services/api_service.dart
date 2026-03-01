import 'dart:convert';
import 'package:http/http.dart' as http;
import '../config/app_config.dart';
import '../models/song.dart';
import 'auth_service.dart';

class ApiService {
  static final ApiService _instance = ApiService._internal();
  factory ApiService() => _instance;
  ApiService._internal();

  final _client = http.Client();

  // Get songs with pagination and search
  Future<Map<String, dynamic>> getSongs({
    int page = 1,
    int pageSize = 20,
    String? query,
  }) async {
    final uri = Uri.parse('${AppConfig.apiBaseUrl}${AppConfig.songsEndpoint}').replace(
      queryParameters: {
        'page': page.toString(),
        'page_size': pageSize.toString(),
        if (query != null && query.isNotEmpty) 'query': query,
      },
    );

    final response = await _client.get(uri);

    if (response.statusCode == 200) {
      final data = json.decode(response.body);
      return {
        'songs': (data['songs'] as List).map((s) => Song.fromJson(s)).toList(),
        'total': data['total'],
        'page': data['page'],
        'page_size': data['page_size'],
      };
    } else {
      throw Exception('Failed to load songs');
    }
  }

  // Get song detail with streaming URL
  Future<Song> getSongDetail(String songId) async {
    final uri = Uri.parse('${AppConfig.apiBaseUrl}${AppConfig.songDetailEndpoint}/$songId');
    final response = await _client.get(uri).timeout(
      const Duration(seconds: 10),
      onTimeout: () {
        throw Exception('Request timeout - check your connection');
      },
    );

    if (response.statusCode == 200) {
      return Song.fromJson(json.decode(response.body));
    } else {
      throw Exception('Failed to load song detail');
    }
  }

  // Get recommendations
  Future<List<Recommendation>> getRecommendations({
    int limit = 20,
  }) async {
    final authService = AuthService();
    final headers = await authService.getAuthHeaders();
    
    final uri = Uri.parse('${AppConfig.apiBaseUrl}/recommendations').replace(
      queryParameters: {'limit': limit.toString()},
    );

    final response = await _client.get(uri, headers: headers);

    if (response.statusCode == 200) {
      final data = json.decode(response.body);
      return (data['recommendations'] as List)
          .map((r) => Recommendation.fromJson(r))
          .toList();
    } else {
      throw Exception('Failed to load recommendations');
    }
  }

  // Record listen start
  Future<void> recordListenStart(String songId) async {
    final authService = AuthService();
    final headers = await authService.getAuthHeaders();
    headers['Content-Type'] = 'application/json';
    
    final uri = Uri.parse('${AppConfig.apiBaseUrl}${AppConfig.listenStartEndpoint}');
    
    await _client.post(
      uri,
      headers: headers,
      body: json.encode({
        'song_id': songId,
        'started_at': DateTime.now().toUtc().toIso8601String(),
      }),
    );
  }

  // Record listen complete
  Future<void> recordListenComplete({
    required String songId,
    required int listenedSeconds,
    required bool completed,
  }) async {
    final authService = AuthService();
    final headers = await authService.getAuthHeaders();
    headers['Content-Type'] = 'application/json';
    
    final uri = Uri.parse('${AppConfig.apiBaseUrl}${AppConfig.listenCompleteEndpoint}');
    
    await _client.post(
      uri,
      headers: headers,
      body: json.encode({
        'song_id': songId,
        'listened_seconds': listenedSeconds,
        'completed': completed,
      }),
    );
  }

  // Get playlists
  Future<Map<String, dynamic>> getPlaylists() async {
    final authService = AuthService();
    final headers = await authService.getAuthHeaders();
    
    final uri = Uri.parse('${AppConfig.apiBaseUrl}/playlists');
    final response = await _client.get(uri, headers: headers);

    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else {
      throw Exception('Failed to load playlists');
    }
  }

  // Get playlist songs
  Future<Map<String, dynamic>> getPlaylistSongs(
    String playlistId,
    int page,
    int pageSize,
  ) async {
    final uri = Uri.parse('${AppConfig.apiBaseUrl}/playlists/$playlistId/songs').replace(
      queryParameters: {
        'page': page.toString(),
        'page_size': pageSize.toString(),
      },
    );

    final response = await _client.get(uri);

    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else {
      throw Exception('Failed to load playlist songs');
    }
  }

  // Delete song (admin only)
  Future<void> deleteSong(String songId) async {
    final authService = AuthService();
    final headers = await authService.getAuthHeaders();
    
    final uri = Uri.parse('${AppConfig.apiBaseUrl}/admin/songs/$songId');
    final response = await _client.delete(uri, headers: headers);

    if (response.statusCode != 200) {
      final error = json.decode(response.body);
      throw Exception(error['detail'] ?? 'Failed to delete song');
    }
  }

  void dispose() {
    _client.close();
  }
}
