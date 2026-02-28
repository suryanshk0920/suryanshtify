import 'package:equatable/equatable.dart';

class Song extends Equatable {
  final String id;
  final String title;
  final String artist;
  final String? album;
  final int duration;
  final String fileUrl;
  final String fileHash;
  final DateTime createdAt;
  final String? streamingUrl;

  const Song({
    required this.id,
    required this.title,
    required this.artist,
    this.album,
    required this.duration,
    required this.fileUrl,
    required this.fileHash,
    required this.createdAt,
    this.streamingUrl,
  });

  factory Song.fromJson(Map<String, dynamic> json) {
    return Song(
      id: json['id'],
      title: json['title'],
      artist: json['artist'],
      album: json['album'],
      duration: json['duration'],
      fileUrl: json['file_url'],
      fileHash: json['file_hash'],
      createdAt: DateTime.parse(json['created_at']),
      streamingUrl: json['streaming_url'],
    );
  }

  String get durationFormatted {
    final minutes = duration ~/ 60;
    final seconds = duration % 60;
    return '$minutes:${seconds.toString().padLeft(2, '0')}';
  }

  @override
  List<Object?> get props => [id];
}

class Recommendation extends Equatable {
  final Song song;
  final double score;
  final String reason;

  const Recommendation({
    required this.song,
    required this.score,
    required this.reason,
  });

  factory Recommendation.fromJson(Map<String, dynamic> json) {
    return Recommendation(
      song: Song.fromJson(json['song']),
      score: (json['score'] as num).toDouble(),
      reason: json['reason'],
    );
  }

  @override
  List<Object?> get props => [song.id];
}
