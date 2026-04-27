import 'dart:io';
import 'package:flutter/material.dart';
import 'package:dio/dio.dart';
import '../models/product_model.dart';
import '../services/api_service.dart';

class ProductProvider extends ChangeNotifier {
  final ApiService _api = ApiService();

  List<ProductModel> _products = [];
  bool _loading = false;
  String? _error;

  int _page = 1;
  int _limit = 10;
  int _total = 0;
  String _search = '';
  String _category = '';

  List<ProductModel> get products => _products;
  bool get loading => _loading;
  String? get error => _error;
  int get total => _total;
  bool get hasMore => _products.length < _total;

  Future<void> fetchProducts({bool reset = false}) async {
    if (reset) {
      _page = 1;
      _products = [];
    }

    _loading = true;
    _error = null;
    notifyListeners();

    try {
      final res = await _api.getProducts(
        page: _page,
        limit: _limit,
        search: _search,
        category: _category,
      );

      final data = res['data'];
      final List rawProducts = data['products'];
      final pagination = data['pagination'];

      final newProducts = rawProducts.map((p) => ProductModel.fromJson(p)).toList();

      if (reset) {
        _products = newProducts;
      } else {
        _products.addAll(newProducts);
      }

      _total = pagination['total'];
      _page++;
    } on DioException catch (e) {
      _error = e.response?.data?['detail'] ?? 'Failed to load products';
    } finally {
      _loading = false;
      notifyListeners();
    }
  }

  void setSearch(String value) {
    _search = value;
    fetchProducts(reset: true);
  }

  void setCategory(String value) {
    _category = value;
    fetchProducts(reset: true);
  }

  void clearFilters() {
    _search = '';
    _category = '';
    fetchProducts(reset: true);
  }

  Future<bool> createProduct(String name, double price, String category) async {
    try {
      await _api.createProduct(name: name, price: price, category: category);
      await fetchProducts(reset: true);
      return true;
    } on DioException catch (e) {
      _error = e.response?.data?['detail'] ?? 'Failed to create product';
      notifyListeners();
      return false;
    }
  }

  Future<bool> updateProduct(String id, {String? name, double? price, String? category}) async {
    try {
      await _api.updateProduct(id, name: name, price: price, category: category);
      await fetchProducts(reset: true);
      return true;
    } on DioException catch (e) {
      _error = e.response?.data?['detail'] ?? 'Failed to update product';
      notifyListeners();
      return false;
    }
  }

  Future<bool> deleteProduct(String id) async {
    try {
      await _api.deleteProduct(id);
      _products.removeWhere((p) => p.id == id);
      _total = (_total - 1).clamp(0, 99999);
      notifyListeners();
      return true;
    } on DioException catch (e) {
      _error = e.response?.data?['detail'] ?? 'Failed to delete product';
      notifyListeners();
      return false;
    }
  }

  Future<bool> uploadImage(String productId, File image) async {
    try {
      final res = await _api.uploadProductImage(productId, image);
      final imageUrl = res['imageUrl'];
      final idx = _products.indexWhere((p) => p.id == productId);
      if (idx != -1) {
        _products[idx] = _products[idx].copyWith(imageUrl: imageUrl);
        notifyListeners();
      }
      return true;
    } on DioException catch (e) {
      _error = e.response?.data?['detail'] ?? 'Failed to upload image';
      notifyListeners();
      return false;
    }
  }
}
