import 'package:flutter/foundation.dart' show kIsWeb;
import 'dart:io' show Platform;

class AppConfig {
  // API Base URL - automatically detects platform
  // PRODUCTION: Update this with your Render backend URL
  static const String _productionApiUrl = 'https://suryanshtify-backend.onrender.com';
  
  // DEVELOPMENT: Local URLs
  static const String _devWebApiUrl = 'http://localhost:8000';
  static const String _devMobileApiUrl = 'http://10.0.2.2:8000'; // Android emulator
  
  // Toggle between production and development
  static const bool _useProduction = true; // Set to false for local development
  
  static String get apiBaseUrl {
    if (_useProduction) {
      return _productionApiUrl;
    }
    
    if (kIsWeb) {
      return _devWebApiUrl;
    } else {
      return _devMobileApiUrl;
    }
  }
  
  static const String userId = 'flutter_user'; // Deprecated - using auth tokens now
  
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
