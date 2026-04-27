class AppConstants {
  // Change this to your backend URL
  static const String baseUrl = 'http://10.0.2.2:8000'; // Android emulator → localhost
  // For real device: use your machine's local IP e.g. 'http://192.168.1.100:8000'

  static const String tokenKey = 'access_token';
  static const String userKey = 'user_data';

  // Roles
  static const String roleAdmin = 'admin';
  static const String roleUser = 'user';
}
