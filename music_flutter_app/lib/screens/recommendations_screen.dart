import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/music_provider.dart';
import '../providers/player_provider.dart';
import '../models/song.dart';

class RecommendationsScreen extends StatelessWidget {
  const RecommendationsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Consumer<MusicProvider>(
      builder: (context, provider, child) {
        if (provider.recommendations.isEmpty) {
          return const Center(
            child: Text('Loading recommendations...'),
          );
        }

        return ListView.builder(
          itemCount: provider.recommendations.length,
          itemBuilder: (context, index) {
            final rec = provider.recommendations[index];
            return RecommendationTile(
              recommendation: rec,
              onTap: () {
                final songs = provider.recommendations.map((r) => r.song).toList();
                context.read<PlayerProvider>().playSong(
                  rec.song,
                  queue: songs,
                );
              },
            );
          },
        );
      },
    );
  }
}

class RecommendationTile extends StatelessWidget {
  final Recommendation recommendation;
  final VoidCallback onTap;

  const RecommendationTile({
    super.key,
    required this.recommendation,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final song = recommendation.song;
    
    return Card(
      margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      child: ListTile(
        leading: const CircleAvatar(
          child: Icon(Icons.music_note),
        ),
        title: Text(
          song.title,
          maxLines: 1,
          overflow: TextOverflow.ellipsis,
        ),
        subtitle: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              '${song.artist} • ${song.durationFormatted}',
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
            ),
            const SizedBox(height: 4),
            Text(
              recommendation.reason,
              style: TextStyle(
                fontSize: 12,
                color: Theme.of(context).colorScheme.primary,
              ),
            ),
          ],
        ),
        trailing: IconButton(
          icon: const Icon(Icons.play_arrow),
          onPressed: onTap,
        ),
        onTap: onTap,
      ),
    );
  }
}
