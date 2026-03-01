import 'package:flutter/foundation.dart' show kIsWeb;
import 'dart:io' show Platform;

class AppConfig {
  // API Base URL - automatically detects platform
  static String get apiBaseUrl {
    if (kIsWeb) {
      // Web: use localhost for development
      return 'http://localhost:8000';
    } else {
      // Mobile: use ngrok or localhost
      // For Android emulator, use 10.0.2.2 instead of localhost
      return 'http://10.0.2.2:8000';
    }
  }
  
  static const String userId = 'flutter_user'; // TODO: Implement auth
  
  // API Endpoints
  static const String songsEndpoint = '/songs';
  static const String songDetailEndpoint = '/songs';
  static const String recommendationsEndpoint = '/recommendations';
  static const String listenStartEndpoint = '/listen/start';
  static const String listenCompleteEndpoint = '/listen/complete';
  
  // Pagination
  static const int pageSize = 20;
  
  // Cache
  static const Duration cacheDuration = Duration(minutes: 5);
}
