#include "runtime/executor/qualcomm_npu_options.h"

#include <charconv>
#include <cstdlib>
#include <cstdint>

#include <array>
#include <string>
#include <vector>

#include "absl/strings/ascii.h"  // from @com_google_absl
#include "absl/strings/str_join.h"  // from @com_google_absl
#include "litert/c/options/litert_qualcomm_options.h"
#include "litert/cc/litert_macros.h"

namespace litert::lm {
namespace {

constexpr char kHtpModeEnv[] = "LITERT_LM_QNN_HTP_PERFORMANCE_MODE";
constexpr char kVtcmSizeEnv[] = "LITERT_LM_QNN_VTCM_SIZE_MB";
constexpr char kNumHvxThreadsEnv[] = "LITERT_LM_QNN_NUM_HVX_THREADS";
constexpr char kGraphPriorityEnv[] = "LITERT_LM_QNN_GRAPH_PRIORITY";

using HtpPerformanceMode = ::litert::qualcomm::QualcommOptions::HtpPerformanceMode;
using GraphPriority = ::litert::qualcomm::QualcommOptions::GraphPriority;

struct HtpPerformanceModeMapping {
  absl::string_view name;
  HtpPerformanceMode mode;
};

constexpr std::array<HtpPerformanceModeMapping, 10> kSupportedHtpModes = {{
    {"default", HtpPerformanceMode::kDefault},
    {"sustained_high_performance", HtpPerformanceMode::kSustainedHighPerformance},
    {"burst", HtpPerformanceMode::kBurst},
    {"high_performance", HtpPerformanceMode::kHighPerformance},
    {"power_saver", HtpPerformanceMode::kPowerSaver},
    {"low_power_saver", HtpPerformanceMode::kLowPowerSaver},
    {"high_power_saver", HtpPerformanceMode::kHighPowerSaver},
    {"low_balanced", HtpPerformanceMode::kLowBalanced},
    {"balanced", HtpPerformanceMode::kBalanced},
    {"extreme_power_saver", HtpPerformanceMode::kExtremePowerSaver},
}};

struct GraphPriorityMapping {
  absl::string_view name;
  GraphPriority priority;
};

constexpr std::array<GraphPriorityMapping, 5> kSupportedGraphPriorities = {{
    {"default", GraphPriority::kDefault},
    {"low", GraphPriority::kLow},
    {"normal", GraphPriority::kNormal},
    {"normal_high", GraphPriority::kNormalHigh},
    {"high", GraphPriority::kHigh},
}};

std::string SupportedHtpModeList() {
  std::vector<std::string> names;
  names.reserve(kSupportedHtpModes.size());
  for (const auto& mapping : kSupportedHtpModes) {
    names.emplace_back(mapping.name);
  }
  return absl::StrJoin(names, ", ");
}

std::string SupportedGraphPriorityList() {
  std::vector<std::string> names;
  names.reserve(kSupportedGraphPriorities.size());
  for (const auto& mapping : kSupportedGraphPriorities) {
    names.emplace_back(mapping.name);
  }
  return absl::StrJoin(names, ", ");
}

::litert::Expected<HtpPerformanceMode> ResolveHtpPerformanceModeFromEnv() {
  const char* value = std::getenv(kHtpModeEnv);
  if (value == nullptr || *value == '\0') {
    return HtpPerformanceMode::kBurst;
  }
  std::string normalized(value);
  absl::AsciiStrToLower(&normalized);
  for (const auto& mapping : kSupportedHtpModes) {
    if (mapping.name == normalized) {
      return mapping.mode;
    }
  }
  return ::litert::Unexpected(
      kLiteRtStatusErrorInvalidArgument,
      std::string(kHtpModeEnv) + " has invalid value '" + normalized +
          "'. Supported values: " + SupportedHtpModeList());
}

::litert::Expected<GraphPriority> ResolveGraphPriorityFromEnv() {
  const char* value = std::getenv(kGraphPriorityEnv);
  if (value == nullptr || *value == '\0') {
    return GraphPriority::kDefault;
  }
  std::string normalized(value);
  absl::AsciiStrToLower(&normalized);
  for (const auto& mapping : kSupportedGraphPriorities) {
    if (mapping.name == normalized) {
      return mapping.priority;
    }
  }
  return ::litert::Unexpected(
      kLiteRtStatusErrorInvalidArgument,
      std::string(kGraphPriorityEnv) + " has invalid value '" + normalized +
          "'. Supported values: " + SupportedGraphPriorityList());
}

::litert::Expected<std::uint32_t> ParseUint32EnvOrDefault(
    const char* env_name, std::uint32_t default_value) {
  const char* value = std::getenv(env_name);
  if (value == nullptr || *value == '\0') {
    return default_value;
  }
  std::uint32_t parsed = 0;
  const char* begin = value;
  const char* end = begin + std::char_traits<char>::length(begin);
  const auto result = std::from_chars(begin, end, parsed);
  if (result.ec != std::errc() || result.ptr != end) {
    return ::litert::Unexpected(
        kLiteRtStatusErrorInvalidArgument,
        std::string(env_name) + " has invalid value '" + value +
            "'. Expected an unsigned integer.");
  }
  return parsed;
}

void ApplyDefaultQualcommSettings(
    ::litert::qualcomm::QualcommOptions& qualcomm_options) {
  qualcomm_options.SetLogLevel(
      ::litert::qualcomm::QualcommOptions::LogLevel::kInfo);
}

::litert::Expected<void> ApplyDefaultQualcommNpuSettings(
    ::litert::qualcomm::QualcommOptions& qualcomm_options) {
  ApplyDefaultQualcommSettings(qualcomm_options);
  LITERT_ASSIGN_OR_RETURN(auto htp_performance_mode,
                          ResolveHtpPerformanceModeFromEnv());
  qualcomm_options.SetHtpPerformanceMode(htp_performance_mode);
  LITERT_ASSIGN_OR_RETURN(auto graph_priority, ResolveGraphPriorityFromEnv());
  qualcomm_options.SetGraphPriority(graph_priority);
  LITERT_ASSIGN_OR_RETURN(auto vtcm_size_mb,
                          ParseUint32EnvOrDefault(kVtcmSizeEnv, 0));
  qualcomm_options.SetVtcmSize(vtcm_size_mb);
  LITERT_ASSIGN_OR_RETURN(auto num_hvx_threads,
                          ParseUint32EnvOrDefault(kNumHvxThreadsEnv, 0));
  LiteRtQualcommOptions raw_options;
  LITERT_RETURN_IF_ERROR(
      LiteRtQualcommOptionsGet(qualcomm_options.Get(), &raw_options));
  LITERT_RETURN_IF_ERROR(
      LiteRtQualcommOptionsSetNumHvxThreads(raw_options, num_hvx_threads));
  std::uint32_t confirmed_num_hvx_threads = 0;
  LITERT_RETURN_IF_ERROR(LiteRtQualcommOptionsGetNumHvxThreads(
      raw_options, &confirmed_num_hvx_threads));
  if (confirmed_num_hvx_threads != num_hvx_threads) {
    return ::litert::Unexpected(
        kLiteRtStatusErrorRuntimeFailure,
        std::string("Failed to apply ") + kNumHvxThreadsEnv +
            ": requested " + std::to_string(num_hvx_threads) +
            ", observed " + std::to_string(confirmed_num_hvx_threads));
  }
  return {};
}

void ApplyDefaultQualcommGpuSettings(
    ::litert::qualcomm::QualcommOptions& qualcomm_options) {
  ApplyDefaultQualcommSettings(qualcomm_options);
  qualcomm_options.SetBackend(
      ::litert::qualcomm::QualcommOptions::Backend::kGpu);
}

}  // namespace

::litert::Expected<void> ConfigureDefaultQualcommNpuLiteRtOptions(
    ::litert::Options& options) {
  LITERT_RETURN_IF_ERROR(
      options.SetHardwareAccelerators(::litert::HwAccelerators::kNpu));
  LITERT_ASSIGN_OR_RETURN(auto& qualcomm_options, options.GetQualcommOptions());
  LITERT_RETURN_IF_ERROR(ApplyDefaultQualcommNpuSettings(qualcomm_options));
  return {};
}

::litert::Expected<::litert::Options> CreateDefaultQualcommNpuLiteRtOptions() {
  LITERT_ASSIGN_OR_RETURN(auto options, ::litert::Options::Create());
  LITERT_RETURN_IF_ERROR(ConfigureDefaultQualcommNpuLiteRtOptions(options));
  return options;
}

::litert::Expected<::litert::qualcomm::QualcommOptions>
CreateDefaultQualcommNpuOptions() {
  LITERT_ASSIGN_OR_RETURN(auto qualcomm_options,
                          ::litert::qualcomm::QualcommOptions::Create());
  LITERT_RETURN_IF_ERROR(ApplyDefaultQualcommNpuSettings(qualcomm_options));
  return qualcomm_options;
}

::litert::Expected<void> ConfigureDefaultQualcommGpuLiteRtOptions(
    ::litert::Options& options) {
  LITERT_RETURN_IF_ERROR(
      options.SetHardwareAccelerators(::litert::HwAccelerators::kNpu));
  LITERT_ASSIGN_OR_RETURN(auto& qualcomm_options, options.GetQualcommOptions());
  ApplyDefaultQualcommGpuSettings(qualcomm_options);
  return {};
}

::litert::Expected<::litert::Options> CreateDefaultQualcommGpuLiteRtOptions() {
  LITERT_ASSIGN_OR_RETURN(auto options, ::litert::Options::Create());
  LITERT_RETURN_IF_ERROR(ConfigureDefaultQualcommGpuLiteRtOptions(options));
  return options;
}

::litert::Expected<::litert::qualcomm::QualcommOptions>
CreateDefaultQualcommGpuOptions() {
  LITERT_ASSIGN_OR_RETURN(auto qualcomm_options,
                          ::litert::qualcomm::QualcommOptions::Create());
  ApplyDefaultQualcommGpuSettings(qualcomm_options);
  return qualcomm_options;
}

}  // namespace litert::lm
