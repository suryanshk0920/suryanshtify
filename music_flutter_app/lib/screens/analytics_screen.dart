import 'package:flutter/material.dart';
import 'dart:convert';
import 'package:http/http.dart' as http;
import '../config/app_config.dart';
import '../services/auth_service.dart';

class AnalyticsScreen extends StatefulWidget {
  const AnalyticsScreen({super.key});

  @override
  State<AnalyticsScreen> createState() => _AnalyticsScreenState();
}

class _AnalyticsScreenState extends State<AnalyticsScreen> {
  bool _isLoading = true;
  Map<String, dynamic>? _overview;
  List<dynamic> _listeners = [];
  List<dynamic> _songs = [];
  int _selectedTab = 0;

  @override
  void initState() {
    super.initState();
    _loadAnalytics();
  }

  Future<void> _loadAnalytics() async {
    setState(() => _isLoading = true);

    try {
      final authService = AuthService();
      final headers = await authService.getAuthHeaders();

      // Load overview
      final overviewResponse = await http.get(
        Uri.parse('${AppConfig.apiBaseUrl}/analytics/overview'),
        headers: headers,
      );

      // Load listeners
      final listenersResponse = await http.get(
        Uri.parse('${AppConfig.apiBaseUrl}/analytics/listeners'),
        headers: headers,
      );

      // Load songs
      final songsResponse = await http.get(
        Uri.parse('${AppConfig.apiBaseUrl}/analytics/songs'),
        headers: headers,
      );

      if (mounted) {
        setState(() {
          if (overviewResponse.statusCode == 200) {
            _overview = json.decode(overviewResponse.body);
          }
          if (listenersResponse.statusCode == 200) {
            _listeners = json.decode(listenersResponse.body)['listeners'];
          }
          if (songsResponse.statusCode == 200) {
            _songs = json.decode(songsResponse.body)['songs'];
          }
          _isLoading = false;
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() => _isLoading = false);
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Failed to load analytics: $e')),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Analytics'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: _loadAnalytics,
          ),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : Column(
              children: [
                _buildOverviewCards(),
                _buildTabBar(),
                Expanded(
                  child: _selectedTab == 0
                      ? _buildListenersTab()
                      : _buildSongsTab(),
                ),
              ],
            ),
    );
  }

  Widget _buildOverviewCards() {
    if (_overview == null) return const SizedBox.shrink();

    return Container(
      padding: const EdgeInsets.all(16),
      child: Row(
        children: [
          Expanded(
            child: _buildStatCard(
              'Total Listeners',
              _overview!['total_listeners'].toString(),
              Icons.people,
              Colors.blue,
            ),
          ),
          const SizedBox(width: 8),
          Expanded(
            child: _buildStatCard(
              'Total Plays',
              _overview!['total_plays'].toString(),
              Icons.play_circle,
              Colors.green,
            ),
          ),
          const SizedBox(width: 8),
          Expanded(
            child: _buildStatCard(
              'Last 7 Days',
              _overview!['recent_plays_7d'].toString(),
              Icons.trending_up,
              Colors.orange,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildStatCard(
      String label, String value, IconData icon, Color color) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          children: [
            Icon(icon, color: color, size: 24),
            const SizedBox(height: 8),
            Text(
              value,
              style: const TextStyle(
                fontSize: 20,
                fontWeight: FontWeight.bold,
              ),
            ),
            Text(
              label,
              style: const TextStyle(fontSize: 11),
              textAlign: TextAlign.center,
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildTabBar() {
    return Container(
      decoration: BoxDecoration(
        border: Border(
          bottom: BorderSide(color: Colors.grey.shade800),
        ),
      ),
      child: Row(
        children: [
          Expanded(
            child: InkWell(
              onTap: () => setState(() => _selectedTab = 0),
              child: Container(
                padding: const EdgeInsets.symmetric(vertical: 12),
                decoration: BoxDecoration(
                  border: Border(
                    bottom: BorderSide(
                      color: _selectedTab == 0
                          ? Theme.of(context).primaryColor
                          : Colors.transparent,
                      width: 2,
                    ),
                  ),
                ),
                child: Text(
                  'Listeners (${_listeners.length})',
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    fontWeight: _selectedTab == 0
                        ? FontWeight.bold
                        : FontWeight.normal,
                  ),
                ),
              ),
            ),
          ),
          Expanded(
            child: InkWell(
              onTap: () => setState(() => _selectedTab = 1),
              child: Container(
                padding: const EdgeInsets.symmetric(vertical: 12),
                decoration: BoxDecoration(
                  border: Border(
                    bottom: BorderSide(
                      color: _selectedTab == 1
                          ? Theme.of(context).primaryColor
                          : Colors.transparent,
                      width: 2,
                    ),
                  ),
                ),
                child: Text(
                  'Songs (${_songs.length})',
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    fontWeight: _selectedTab == 1
                        ? FontWeight.bold
                        : FontWeight.normal,
                  ),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildListenersTab() {
    if (_listeners.isEmpty) {
      return const Center(child: Text('No listeners yet'));
    }

    return ListView.builder(
      itemCount: _listeners.length,
      itemBuilder: (context, index) {
        final listener = _listeners[index];
        return ListTile(
          leading: CircleAvatar(
            child: Text(listener['display_name'][0].toUpperCase()),
          ),
          title: Text(listener['display_name']),
          subtitle: Text(listener['email']),
          trailing: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            crossAxisAlignment: CrossAxisAlignment.end,
            children: [
              Text(
                '${listener['play_count']} plays',
                style: const TextStyle(fontWeight: FontWeight.bold),
              ),
              if (listener['last_played'] != null)
                Text(
                  _formatDate(listener['last_played']),
                  style: const TextStyle(fontSize: 11, color: Colors.grey),
                ),
            ],
          ),
        );
      },
    );
  }

  Widget _buildSongsTab() {
    if (_songs.isEmpty) {
      return const Center(child: Text('No songs yet'));
    }

    return ListView.builder(
      itemCount: _songs.length,
      itemBuilder: (context, index) {
        final song = _songs[index];
        return ListTile(
          leading: CircleAvatar(
            child: Text((index + 1).toString()),
          ),
          title: Text(song['title']),
          subtitle: Text(song['artist']),
          trailing: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            crossAxisAlignment: CrossAxisAlignment.end,
            children: [
              Text(
                '${song['play_count']} plays',
                style: const TextStyle(fontWeight: FontWeight.bold),
              ),
              Icon(
                song['play_count'] > 10
                    ? Icons.trending_up
                    : Icons.music_note,
                size: 16,
                color: song['play_count'] > 10 ? Colors.green : Colors.grey,
              ),
            ],
          ),
        );
      },
    );
  }

  String _formatDate(String dateStr) {
    try {
      final date = DateTime.parse(dateStr);
      final now = DateTime.now();
      final diff = now.difference(date);

      if (diff.inDays == 0) {
        return 'Today';
      } else if (diff.inDays == 1) {
        return 'Yesterday';
      } else if (diff.inDays < 7) {
        return '${diff.inDays}d ago';
      } else {
        return '${date.day}/${date.month}/${date.year}';
      }
    } catch (e) {
      return '';
    }
  }
}
