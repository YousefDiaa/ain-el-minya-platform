import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../../core/config/theme.dart';
import '../../../core/l10n/app_localizations.dart';
import '../../../core/router/route_paths.dart';
import '../../../core/utils/validators.dart';
import '../../../core/widgets/ds.dart';
import '../providers/auth_provider.dart';

class OtpVerifyScreen extends ConsumerStatefulWidget {
  final String phone;

  const OtpVerifyScreen({super.key, required this.phone});

  @override
  ConsumerState<OtpVerifyScreen> createState() => _OtpVerifyScreenState();
}

class _OtpVerifyScreenState extends ConsumerState<OtpVerifyScreen> {
  final _otpController = TextEditingController();
  final _formKey = GlobalKey<FormState>();
  int _secondsRemaining = 120;
  Timer? _timer;

  @override
  void initState() {
    super.initState();
    _startTimer();
  }

  void _startTimer() {
    _timer?.cancel();
    _secondsRemaining = 120;
    _timer = Timer.periodic(const Duration(seconds: 1), (timer) {
      if (_secondsRemaining > 0) {
        setState(() => _secondsRemaining--);
      } else {
        timer.cancel();
      }
    });
  }

  @override
  void dispose() {
    _timer?.cancel();
    _otpController.dispose();
    super.dispose();
  }

  Future<void> _handleVerify() async {
    if (!_formKey.currentState!.validate()) return;

    final code = _otpController.text.trim();
    final outcome =
        await ref.read(authStateProvider.notifier).verifyOtp(widget.phone, code);

    if (!mounted) return;
    switch (outcome) {
      case OtpVerifyOutcome.authenticated:
        context.go(RoutePaths.map);
      case OtpVerifyOutcome.requiresRegistration:
        // Verified phone with no account: finish signup, then enter the app.
        context.push(RoutePaths.signup, extra: widget.phone);
      case OtpVerifyOutcome.failed:
        break;
    }
  }

  Future<void> _handleResend() async {
    if (_secondsRemaining > 0) return;
    final success = await ref.read(authStateProvider.notifier).requestOtp(widget.phone);
    if (mounted && success) {
      _startTimer();
    }
  }

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    final authState = ref.watch(authStateProvider);

    return Scaffold(
      appBar: AppBar(
        title: Text(l10n.otpTitle),
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          onPressed: () => context.canPop() ? context.pop() : context.go(RoutePaths.login),
        ),
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(
            AppSpacing.page,
            AppSpacing.section,
            AppSpacing.page,
            AppSpacing.section,
          ),
          child: Form(
            key: _formKey,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Center(
                  child: Container(
                    width: 72,
                    height: 72,
                    decoration: BoxDecoration(
                      color: scheme.secondaryContainer.withValues(alpha: 0.7),
                      shape: BoxShape.circle,
                    ),
                    child: Icon(Icons.sms_outlined, size: 32, color: scheme.primary),
                  ),
                ),
                const SizedBox(height: AppSpacing.xl),
                Text(
                  l10n.otpSubtitle,
                  textAlign: TextAlign.center,
                  style: theme.textTheme.titleMedium,
                ),
                const SizedBox(height: AppSpacing.xs),
                Text(
                  widget.phone,
                  textAlign: TextAlign.center,
                  textDirection: TextDirection.ltr,
                  style: TextStyle(
                    fontFamily: AppTheme.monoFamily,
                    fontSize: 16,
                    fontWeight: FontWeight.w600,
                    color: scheme.primary,
                  ),
                ),
                const SizedBox(height: AppSpacing.section),

                DsCard(
                  padding: const EdgeInsets.all(AppSpacing.lg),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      TextFormField(
                        controller: _otpController,
                        keyboardType: TextInputType.number,
                        maxLength: 6,
                        textAlign: TextAlign.center,
                        style: TextStyle(
                          fontFamily: AppTheme.monoFamily,
                          fontSize: 26,
                          letterSpacing: 12,
                          fontWeight: FontWeight.w600,
                          color: scheme.onSurface,
                        ),
                        decoration: InputDecoration(
                          hintText: '------',
                          hintStyle: TextStyle(
                            fontFamily: AppTheme.monoFamily,
                            fontSize: 26,
                            letterSpacing: 12,
                            color: scheme.outlineVariant,
                          ),
                          counterText: '',
                        ),
                        validator: (val) => Validators.validateOtp(val),
                      ),
                      const SizedBox(height: AppSpacing.md),
                      if (authState.errorMessage != null) ...[
                        Container(
                          padding: const EdgeInsets.all(AppSpacing.md),
                          margin: const EdgeInsets.only(bottom: AppSpacing.md),
                          decoration: BoxDecoration(
                            color: scheme.errorContainer,
                            borderRadius: const BorderRadius.all(AppRadius.base),
                          ),
                          child: Text(
                            authState.errorMessage!,
                            style: TextStyle(color: scheme.onErrorContainer, fontSize: 13),
                            textAlign: TextAlign.center,
                          ),
                        ),
                      ],
                      DsPrimaryButton(
                        label: authState.isLoading ? l10n.loading : l10n.verify,
                        onPressed: authState.isLoading ? null : _handleVerify,
                      ),
                      const SizedBox(height: AppSpacing.sm),
                      Center(
                        child: TextButton(
                          onPressed: _secondsRemaining == 0 ? _handleResend : null,
                          child: Text(
                            _secondsRemaining > 0
                                ? '${l10n.resendOtp} ($_secondsRemaining)'
                                : l10n.resendOtp,
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
