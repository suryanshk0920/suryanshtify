import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../config/app_config.dart';
import '../providers/music_provider.dart';
import '../providers/player_provider.dart';
import '../providers/auth_provider.dart';
import '../providers/playlist_provider.dart';
import '../widgets/song_list.dart';
import '../widgets/player_bar.dart';
import '../widgets/search_bar.dart' as custom;
import 'recommendations_screen.dart';
import 'profile_screen.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  int _selectedIndex = 0;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<PlaylistProvider>().loadPlaylists();
      context.read<MusicProvider>().loadSongs();
    });
  }

  @override
  Widget build(BuildContext context) {
    final authProvider = context.watch<AuthProvider>();
    final user = authProvider.currentUser;

    return Scaffold(
      appBar: AppBar(
        title: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('Suryanshtify'),
            if (!AppConfig.isProduction)
              Text(
                AppConfig.environmentName,
                style: const TextStyle(
                  fontSize: 10,
                  color: Colors.orange,
                  fontWeight: FontWeight.bold,
                ),
              ),
          ],
        ),
        elevation: 0,
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: () async {
              await context.read<MusicProvider>().loadSongs(refresh: true);
              await context.read<PlaylistProvider>().loadPlaylists();
              if (context.mounted) {
                ScaffoldMessenger.of(context).showSnackBar(
                  const SnackBar(
                    content: Text('Refreshed!'),
                    duration: Duration(seconds: 1),
                  ),
                );
              }
            },
            tooltip: 'Refresh',
          ),
          IconButton(
            icon: CircleAvatar(
              radius: 16,
              backgroundColor: Theme.of(context).primaryColor,
              child: Text(
                user?.displayName[0].toUpperCase() ?? 'U',
                style: const TextStyle(fontSize: 14, color: Colors.white),
              ),
            ),
            onPressed: () {
              Navigator.of(context).push(
                MaterialPageRoute(
                  builder: (context) => const ProfileScreen(),
                ),
              );
            },
          ),
        ],
      ),
      body: Column(
        children: [
          Expanded(
            child: IndexedStack(
              index: _selectedIndex,
              children: const [
                RecordingsTab(),
                BrowseTab(),
                RecommendationsScreen(),
              ],
            ),
          ),
          const PlayerBar(),
        ],
      ),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _selectedIndex,
        onDestinationSelected: (index) {
          setState(() => _selectedIndex = index);
          if (index == 2) {
            context.read<MusicProvider>().loadRecommendations();
          }
        },
        destinations: const [
          NavigationDestination(
            icon: Icon(Icons.mic),
            label: "Sury's Recordings",
          ),
          NavigationDestination(
            icon: Icon(Icons.library_music),
            label: 'All Songs',
          ),
          NavigationDestination(
            icon: Icon(Icons.recommend),
            label: 'For You',
          ),
        ],
      ),
    );
  }
}

class RecordingsTab extends StatelessWidget {
  const RecordingsTab({super.key});

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.all(16.0),
          child: Text(
            "Sury's Original Recordings",
            style: Theme.of(context).textTheme.titleLarge,
          ),
        ),
        const Expanded(child: SongList()),
      ],
    );
  }
}

class BrowseTab extends StatelessWidget {
  const BrowseTab({super.key});

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.all(16.0),
          child: custom.SearchBar(
            onSearch: (query) {
              context.read<MusicProvider>().searchSongs(query);
            },
          ),
        ),
        const Expanded(child: SongList()),
      ],
    );
  }
}
