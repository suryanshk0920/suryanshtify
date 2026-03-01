class Playlist {
  final String id;
  final String name;
  final String? description;
  final String ownerId;
  final bool isSystem;
  final DateTime createdAt;

  Playlist({
    required this.id,
    required this.name,
    this.description,
    required this.ownerId,
    required this.isSystem,
    required this.createdAt,
  });

  factory Playlist.fromJson(Map<String, dynamic> json) {
    return Playlist(
      id: json['id'] as String,
      name: json['name'] as String,
      description: json['description'] as String?,
      ownerId: json['owner_id'] as String,
      isSystem: json['is_system'] as bool? ?? false,
      createdAt: DateTime.parse(json['created_at'] as String),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'name': name,
      'description': description,
      'owner_id': ownerId,
      'is_system': isSystem,
      'created_at': createdAt.toIso8601String(),
    };
  }
}
