import 'dart:async';
import 'package:http/http.dart' as http;
import '../config/app_config.dart';

class BackendHealthService {
  static final BackendHealthService _instance = BackendHealthService._internal();
  factory BackendHealthService() => _instance;
  BackendHealthService._internal();

  bool _isHealthy = false;
  bool _isChecking = false;

  bool get isHealthy => _isHealthy;
  bool get isChecking => _isChecking;

  /// Wake up the backend and wait for it to be ready
  /// Returns true when backend is ready, false if timeout
  Future<bool> wakeUpBackend({int maxWaitSeconds = 60}) async {
    if (_isHealthy) return true;
    if (_isChecking) return false;

    _isChecking = true;

    try {
      final startTime = DateTime.now();
      
      // Keep pinging until backend responds or timeout
      while (DateTime.now().difference(startTime).inSeconds < maxWaitSeconds) {
        try {
          final response = await http.get(
            Uri.parse('${AppConfig.apiBaseUrl}/songs?page=1&page_size=1'),
          ).timeout(
            const Duration(seconds: 10),
            onTimeout: () => http.Response('Timeout', 408),
          );

          if (response.statusCode == 200) {
            _isHealthy = true;
            _isChecking = false;
            return true;
          }
        } catch (e) {
          // Backend not ready yet, wait and retry
        }

        // Wait 2 seconds before next attempt
        await Future.delayed(const Duration(seconds: 2));
      }

      _isChecking = false;
      return false;
    } catch (e) {
      _isChecking = false;
      return false;
    }
  }

  /// Quick health check (doesn't wait)
  Future<bool> checkHealth() async {
    try {
      final response = await http.get(
        Uri.parse('${AppConfig.apiBaseUrl}/songs?page=1&page_size=1'),
      ).timeout(const Duration(seconds: 5));

      _isHealthy = response.statusCode == 200;
      return _isHealthy;
    } catch (e) {
      _isHealthy = false;
      return false;
    }
  }

  void reset() {
    _isHealthy = false;
    _isChecking = false;
  }
}
