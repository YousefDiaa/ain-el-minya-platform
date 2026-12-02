import 'dart:async';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../../core/network/api_service.dart';
import '../../report/data/models/report_model.dart';

class MyReportsState {
  final bool isLoading;
  final List<ReportModel> reports;
  final String? selectedStatus;
  final String? errorMessage;

  const MyReportsState({
    this.isLoading = false,
    this.reports = const [],
    this.selectedStatus,
    this.errorMessage,
  });

  MyReportsState copyWith({
    bool? isLoading,
    List<ReportModel>? reports,
    String? selectedStatus,
    String? errorMessage,
  }) {
    return MyReportsState(
      isLoading: isLoading ?? this.isLoading,
      reports: reports ?? this.reports,
      selectedStatus: selectedStatus ?? this.selectedStatus,
      errorMessage: errorMessage,
    );
  }
}

final myReportsProvider =
    StateNotifierProvider<MyReportsNotifier, MyReportsState>((ref) {
  final apiService = ref.watch(apiServiceProvider);
  return MyReportsNotifier(apiService);
});

class MyReportsNotifier extends StateNotifier<MyReportsState> {
  final ApiService _apiService;
  Timer? _refreshTimer;

  MyReportsNotifier(this._apiService) : super(const MyReportsState()) {
    fetchReports();
    _startAutoRefresh();
  }

  void _startAutoRefresh() {
    _refreshTimer?.cancel();
    _refreshTimer = Timer.periodic(const Duration(seconds: 10), (_) {
      silentRefresh();
    });
  }

  Future<void> silentRefresh() async {
    try {
      final response = await _apiService.getMyReports(status: state.selectedStatus);
      if (response.statusCode == 200 && response.data != null) {
        final list = (response.data as List<dynamic>)
            .map((e) => ReportModel.fromJson(e as Map<String, dynamic>))
            .toList();
        state = state.copyWith(reports: list);
      }
    } catch (_) {}
  }

  @override
  void dispose() {
    _refreshTimer?.cancel();
    super.dispose();
  }

  Future<void> fetchReports({String? status}) async {
    state = state.copyWith(isLoading: true, errorMessage: null);
    try {
      final response = await _apiService.getMyReports(status: status);
      if (response.statusCode == 200 && response.data != null) {
        final list = (response.data as List<dynamic>)
            .map((e) => ReportModel.fromJson(e as Map<String, dynamic>))
            .toList();
        state = state.copyWith(
          isLoading: false,
          reports: list,
          selectedStatus: status,
        );
      } else {
        state = state.copyWith(isLoading: false);
      }
    } catch (e) {
      state = state.copyWith(
        isLoading: false,
        errorMessage: 'تعذر تحميل البلاغات: $e',
      );
    }
  }

  Future<void> filterByStatus(String? status) async {
    await fetchReports(status: status);
  }
}

final reportDetailProvider = FutureProvider.family<ReportDetailModel, String>((ref, id) async {
  final apiService = ref.watch(apiServiceProvider);
  final response = await apiService.getReportDetail(id);
  return ReportDetailModel.fromJson(response.data as Map<String, dynamic>);
});
