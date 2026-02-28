import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/music_provider.dart';
import '../providers/player_provider.dart';
import '../models/song.dart';
import 'package:shimmer/shimmer.dart';

class SongList extends StatefulWidget {
  const SongList({super.key});

  @override
  State<SongList> createState() => _SongListState();
}

class _SongListState extends State<SongList> {
  final _scrollController = ScrollController();

  @override
  void initState() {
    super.initState();
    _scrollController.addListener(_onScroll);
  }

  void _onScroll() {
    if (_scrollController.position.pixels >= 
        _scrollController.position.maxScrollExtent - 200) {
      final provider = context.read<MusicProvider>();
      if (!provider.isLoading && provider.hasMore) {
        provider.loadSongs();
      }
    }
  }

  @override
  void dispose() {
    _scrollController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Consumer<MusicProvider>(
      builder: (context, provider, child) {
        if (provider.songs.isEmpty && provider.isLoading) {
          return _buildShimmerLoading();
        }

        if (provider.songs.isEmpty) {
          return const Center(child: Text('No songs found'));
        }

        return RefreshIndicator(
          onRefresh: () => provider.loadSongs(refresh: true),
          child: ListView.builder(
            controller: _scrollController,
            itemCount: provider.songs.length + (provider.hasMore ? 1 : 0),
            itemBuilder: (context, index) {
              if (index >= provider.songs.length) {
                return const Center(
                  child: Padding(
                    padding: EdgeInsets.all(16.0),
                    child: CircularProgressIndicator(),
                  ),
                );
              }

              final song = provider.songs[index];
              return SongTile(
                song: song,
                onTap: () {
                  context.read<PlayerProvider>().playSong(
                    song,
                    queue: provider.songs,
                  );
                },
              );
            },
          ),
        );
      },
    );
  }

  Widget _buildShimmerLoading() {
    return ListView.builder(
      itemCount: 10,
      itemBuilder: (context, index) {
        return Shimmer.fromColors(
          baseColor: Colors.grey[800]!,
          highlightColor: Colors.grey[700]!,
          child: ListTile(
            leading: const CircleAvatar(radius: 24),
            title: Container(
              height: 16,
              width: double.infinity,
              color: Colors.white,
            ),
            subtitle: Container(
              height: 12,
              width: 100,
              color: Colors.white,
              margin: const EdgeInsets.only(top: 8),
            ),
          ),
        );
      },
    );
  }
}

class SongTile extends StatelessWidget {
  final Song song;
  final VoidCallback onTap;

  const SongTile({
    super.key,
    required this.song,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return Consumer<PlayerProvider>(
      builder: (context, player, child) {
        final isCurrentSong = player.currentSong?.id == song.id;
        final isLoading = isCurrentSong && player.playerState == PlayerLoadingState.loading;

        return ListTile(
          leading: Stack(
            alignment: Alignment.center,
            children: [
              CircleAvatar(
                backgroundColor: isCurrentSong 
                    ? Theme.of(context).colorScheme.primary 
                    : null,
                child: isLoading
                    ? const SizedBox(
                        width: 20,
                        height: 20,
                        child: CircularProgressIndicator(
                          strokeWidth: 2,
                          color: Colors.white,
                        ),
                      )
                    : Icon(
                        isCurrentSong && player.isPlaying
                            ? Icons.graphic_eq
                            : Icons.music_note,
                      ),
              ),
            ],
          ),
          title: Text(
            song.title,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: TextStyle(
              fontWeight: isCurrentSong ? FontWeight.bold : FontWeight.normal,
              color: isCurrentSong 
                  ? Theme.of(context).colorScheme.primary 
                  : null,
            ),
          ),
          subtitle: Text(
            '${song.artist} • ${song.durationFormatted}',
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
          ),
          trailing: isLoading
              ? const SizedBox(
                  width: 24,
                  height: 24,
                  child: CircularProgressIndicator(strokeWidth: 2),
                )
              : IconButton(
                  icon: Icon(
                    isCurrentSong && player.isPlaying
                        ? Icons.pause_circle
                        : Icons.play_circle,
                  ),
                  onPressed: isCurrentSong
                      ? player.togglePlayPause
                      : onTap,
                ),
          onTap: onTap,
        );
      },
    );
  }
}
