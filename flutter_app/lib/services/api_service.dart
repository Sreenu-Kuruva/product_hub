import 'dart:io';
import 'package:dio/dio.dart';
import '../utils/constants.dart';
import 'secure_storage_service.dart';

class ApiService {
  static final ApiService _instance = ApiService._internal();
  factory ApiService() => _instance;
  ApiService._internal();

  late final Dio _dio;

  void init() {
    _dio = Dio(
      BaseOptions(
        baseUrl: AppConstants.baseUrl,
        connectTimeout: const Duration(seconds: 15),
        receiveTimeout: const Duration(seconds: 15),
        headers: {'Content-Type': 'application/json'},
      ),
    );

    _dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) async {
          final token = await SecureStorageService.getToken();
          if (token != null) {
            options.headers['Authorization'] = 'Bearer $token';
          }
          return handler.next(options);
        },
        onError: (error, handler) {
          return handler.next(error);
        },
      ),
    );
  }

  // AUTH
  Future<Map<String, dynamic>> register({
    required String name,
    required String email,
    required String password,
    required String role,
  }) async {
    final res = await _dio.post('/api/auth/register', data: {
      'name': name,
      'email': email,
      'password': password,
      'role': role,
    });
    return res.data;
  }

  Future<Map<String, dynamic>> login({
    required String email,
    required String password,
  }) async {
    final res = await _dio.post('/api/auth/login', data: {
      'email': email,
      'password': password,
    });
    return res.data;
  }

  Future<Map<String, dynamic>> getMe() async {
    final res = await _dio.get('/api/auth/me');
    return res.data;
  }

  Future<void> logout() async {
    try {
      await _dio.post('/api/auth/logout');
    } catch (_) {}
  }

  // PRODUCTS
  Future<Map<String, dynamic>> getProducts({
    int page = 1,
    int limit = 10,
    String? search,
    String? category,
  }) async {
    final res = await _dio.get('/api/products', queryParameters: {
      'page': page,
      'limit': limit,
      if (search != null && search.isNotEmpty) 'search': search,
      if (category != null && category.isNotEmpty) 'category': category,
    });
    return res.data;
  }

  Future<Map<String, dynamic>> getProduct(String id) async {
    final res = await _dio.get('/api/products/$id');
    return res.data;
  }

  Future<Map<String, dynamic>> createProduct({
    required String name,
    required double price,
    required String category,
  }) async {
    final res = await _dio.post('/api/products', data: {
      'name': name,
      'price': price,
      'category': category,
    });
    return res.data;
  }

  Future<Map<String, dynamic>> updateProduct(
    String id, {
    String? name,
    double? price,
    String? category,
  }) async {
    final data = <String, dynamic>{};
    if (name != null) data['name'] = name;
    if (price != null) data['price'] = price;
    if (category != null) data['category'] = category;

    final res = await _dio.put('/api/products/$id', data: data);
    return res.data;
  }

  Future<void> deleteProduct(String id) async {
    await _dio.delete('/api/products/$id');
  }

  Future<Map<String, dynamic>> uploadProductImage(String id, File imageFile) async {
    final formData = FormData.fromMap({
      'image': await MultipartFile.fromFile(
        imageFile.path,
        filename: imageFile.path.split('/').last,
      ),
    });
    final res = await _dio.post('/api/products/$id/image', data: formData);
    return res.data;
  }

  String getImageUrl(String? path) {
    if (path == null || path.isEmpty) return '';
    if (path.startsWith('http')) return path;
    return '${AppConstants.baseUrl}$path';
  }
}
