import 'package:flutter/foundation.dart' show kIsWeb;
import 'dart:io' show Platform;

class AppConfig {
  // API Base URL - automatically detects platform
  // PRODUCTION: Update this with your Render backend URL
  static const String _productionApiUrl = 'https://suryanshtify-backend.onrender.com';
  
  // DEVELOPMENT: Local URLs
  static const String _devWebApiUrl = 'http://localhost:8000';
  static const String _devMobileApiUrl = 'http://10.0.2.2:8000'; // Android emulator
  
  // NGROK: For testing on real device (update with your ngrok URL)
  static const String _ngrokUrl = 'https://your-ngrok-url.ngrok-free.app';
  
  // Toggle between production and development
  static const bool _useProduction = false; // Set to false for local development
  static const bool _useNgrok = false; // Set to true for real device testing with ngrok
  
  static String get apiBaseUrl {
    if (_useProduction) {
      return _productionApiUrl;
    }
    
    if (_useNgrok) {
      return _ngrokUrl;
    }
    
    if (kIsWeb) {
      return _devWebApiUrl;
    } else {
      return _devMobileApiUrl;
    }
  }
  
  // Debug info - shows which environment you're using
  static String get environmentName {
    if (_useProduction) return 'PRODUCTION';
    if (_useNgrok) return 'NGROK';
    if (kIsWeb) return 'LOCAL (Web)';
    return 'LOCAL (Mobile)';
  }
  
  static bool get isProduction => _useProduction;
  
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
