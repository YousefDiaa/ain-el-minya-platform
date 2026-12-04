import 'dart:async';
import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../../core/network/api_service.dart';
import '../../report/data/models/report_model.dart';

/// Result of a support (upvote) attempt, so the UI can say what happened.
enum UpvoteOutcome { success, alreadyUpvoted, failed }

class MapState {
  final bool isLoading;
  final List<MapReportFeature> features;
  final String? selectedCategory;
  final String? errorMessage;

  const MapState({
    this.isLoading = false,
    this.features = const [],
    this.selectedCategory,
    this.errorMessage,
  });

  MapState copyWith({
    bool? isLoading,
    List<MapReportFeature>? features,
    String? selectedCategory,
    String? errorMessage,
  }) {
    return MapState(
      isLoading: isLoading ?? this.isLoading,
      features: features ?? this.features,
      selectedCategory: selectedCategory ?? this.selectedCategory,
      errorMessage: errorMessage,
    );
  }
}

final mapStateProvider = StateNotifierProvider<MapNotifier, MapState>((ref) {
  final apiService = ref.watch(apiServiceProvider);
  return MapNotifier(apiService);
});

class MapNotifier extends StateNotifier<MapState> {
  final ApiService _apiService;
  Timer? _refreshTimer;

  MapNotifier(this._apiService) : super(const MapState()) {
    fetchMapReports();
    _startAutoRefresh();
  }

  void _startAutoRefresh() {
    _refreshTimer?.cancel();
    _refreshTimer = Timer.periodic(const Duration(seconds: 8), (_) {
      silentRefresh();
    });
  }

  Future<void> silentRefresh() async {
    try {
      final response = await _apiService.getPublicMapReports(category: state.selectedCategory);
      if (response.statusCode == 200 && response.data != null) {
        final data = response.data as Map<String, dynamic>;
        final rawFeatures = data['features'] as List<dynamic>? ?? [];
        final features = rawFeatures
            .map((e) => MapReportFeature.fromGeoJson(e as Map<String, dynamic>))
            .toList();

        state = state.copyWith(features: features);
      }
    } catch (_) {}
  }

  @override
  void dispose() {
    _refreshTimer?.cancel();
    super.dispose();
  }

  Future<void> fetchMapReports({String? category}) async {
    state = state.copyWith(isLoading: true, errorMessage: null);
    try {
      final response = await _apiService.getPublicMapReports(category: category);
      if (response.statusCode == 200 && response.data != null) {
        final data = response.data as Map<String, dynamic>;
        final rawFeatures = data['features'] as List<dynamic>? ?? [];
        final features = rawFeatures
            .map((e) => MapReportFeature.fromGeoJson(e as Map<String, dynamic>))
            .toList();

        state = state.copyWith(
          isLoading: false,
          features: features,
          selectedCategory: category,
        );
      } else {
        state = state.copyWith(isLoading: false);
      }
    } catch (e) {
      state = state.copyWith(
        isLoading: false,
        errorMessage: 'تعذر تحميل بيانات الخريطة: $e',
      );
    }
  }

  Future<void> filterCategory(String? category) async {
    await fetchMapReports(category: category);
  }

  Future<UpvoteOutcome> upvoteReport(String reportId) async {
    try {
      final response = await _apiService.upvoteReport(reportId);
      if (response.statusCode == 200) {
        // Refresh markers so the support count updates.
        await fetchMapReports(category: state.selectedCategory);
        return UpvoteOutcome.success;
      }
      return UpvoteOutcome.failed;
    } on DioException catch (e) {
      if (e.response?.statusCode == 409) {
        return UpvoteOutcome.alreadyUpvoted;
      }
      return UpvoteOutcome.failed;
    } catch (_) {
      return UpvoteOutcome.failed;
    }
  }
}
