#include "runtime/executor/qualcomm_npu_options.h"

#include <cstdlib>
#include <optional>
#include <string>

#include "gmock/gmock.h"
#include "gtest/gtest.h"
#include "litert/cc/litert_common.h"
#include "litert/cc/litert_options.h"
#include "litert/cc/options/litert_qualcomm_options.h"

namespace litert::lm {
namespace {

constexpr char kHtpModeEnv[] = "LITERT_LM_QNN_HTP_PERFORMANCE_MODE";
constexpr char kVtcmSizeEnv[] = "LITERT_LM_QNN_VTCM_SIZE_MB";
constexpr char kNumHvxThreadsEnv[] = "LITERT_LM_QNN_NUM_HVX_THREADS";
constexpr char kGraphPriorityEnv[] = "LITERT_LM_QNN_GRAPH_PRIORITY";

class ScopedEnvVar {
 public:
  ScopedEnvVar(const char* env_name, std::optional<std::string> value)
      : env_name_(env_name), original_(GetCurrentValue(env_name)) {
    if (value.has_value()) {
      setenv(env_name_, value->c_str(), /*overwrite=*/1);
    } else {
      unsetenv(env_name_);
    }
  }

  ~ScopedEnvVar() {
    if (original_.has_value()) {
      setenv(env_name_, original_->c_str(), /*overwrite=*/1);
    } else {
      unsetenv(env_name_);
    }
  }

 private:
  static std::optional<std::string> GetCurrentValue(const char* env_name) {
    const char* value = std::getenv(env_name);
    if (value == nullptr) {
      return std::nullopt;
    }
    return std::string(value);
  }

  const char* env_name_;
  std::optional<std::string> original_;
};

TEST(QualcommNpuOptionsTest, CreatesLiteRtOptionsForNpuExecution) {
  ScopedEnvVar scoped_htp_env(kHtpModeEnv, std::nullopt);
  ScopedEnvVar scoped_vtcm_env(kVtcmSizeEnv, std::nullopt);
  auto options = CreateDefaultQualcommNpuLiteRtOptions();
  ASSERT_TRUE(options.HasValue()) << options.Error();

  auto accelerators = options->GetHardwareAccelerators();
  ASSERT_TRUE(accelerators.HasValue()) << accelerators.Error();
  EXPECT_EQ(*accelerators,
            static_cast<LiteRtHwAcceleratorSet>(
                ::litert::HwAccelerators::kNpu));

  auto qualcomm_options = options->GetQualcommOptions();
  ASSERT_TRUE(qualcomm_options.HasValue()) << qualcomm_options.Error();
  EXPECT_EQ(qualcomm_options->GetLogLevel(),
            ::litert::qualcomm::QualcommOptions::LogLevel::kInfo);
  EXPECT_EQ(qualcomm_options->GetHtpPerformanceMode(),
            ::litert::qualcomm::QualcommOptions::HtpPerformanceMode::kBurst);
  EXPECT_EQ(qualcomm_options->GetVtcmSize(), 0);
}

TEST(QualcommNpuOptionsTest, UsesBurstHtpPerformanceMode) {
  ScopedEnvVar scoped_env(kHtpModeEnv, std::nullopt);
  auto options = CreateDefaultQualcommNpuOptions();
  ASSERT_TRUE(options.HasValue()) << options.Error();
  EXPECT_EQ(options->GetHtpPerformanceMode(),
            ::litert::qualcomm::QualcommOptions::HtpPerformanceMode::kBurst);
}

TEST(QualcommNpuOptionsTest, UsesBalancedHtpPerformanceModeFromEnv) {
  ScopedEnvVar scoped_env(kHtpModeEnv, std::string("balanced"));
  auto options = CreateDefaultQualcommNpuOptions();
  ASSERT_TRUE(options.HasValue()) << options.Error();
  EXPECT_EQ(options->GetHtpPerformanceMode(),
            ::litert::qualcomm::QualcommOptions::HtpPerformanceMode::kBalanced);
}

TEST(QualcommNpuOptionsTest, UsesDefaultGraphPriorityWhenUnset) {
  ScopedEnvVar scoped_env(kGraphPriorityEnv, std::nullopt);
  auto options = CreateDefaultQualcommNpuOptions();
  ASSERT_TRUE(options.HasValue()) << options.Error();
  EXPECT_EQ(options->GetGraphPriority(),
            ::litert::qualcomm::QualcommOptions::GraphPriority::kDefault);
}

TEST(QualcommNpuOptionsTest, UsesHighGraphPriorityFromEnv) {
  ScopedEnvVar scoped_env(kGraphPriorityEnv, std::string("high"));
  auto options = CreateDefaultQualcommNpuOptions();
  ASSERT_TRUE(options.HasValue()) << options.Error();
  EXPECT_EQ(options->GetGraphPriority(),
            ::litert::qualcomm::QualcommOptions::GraphPriority::kHigh);
}

TEST(QualcommNpuOptionsTest, RejectsInvalidHtpPerformanceModeFromEnv) {
  ScopedEnvVar scoped_env(kHtpModeEnv,
                          std::string("turbo_mode_that_does_not_exist"));
  auto options = CreateDefaultQualcommNpuOptions();
  ASSERT_FALSE(options.HasValue());
  EXPECT_THAT(std::string(options.Error().Message()),
              testing::HasSubstr("LITERT_LM_QNN_HTP_PERFORMANCE_MODE"));
  EXPECT_THAT(std::string(options.Error().Message()),
              testing::HasSubstr("turbo_mode_that_does_not_exist"));
}

TEST(QualcommNpuOptionsTest, RejectsInvalidGraphPriorityFromEnv) {
  ScopedEnvVar scoped_env(kGraphPriorityEnv,
                          std::string("priority_that_does_not_exist"));
  auto options = CreateDefaultQualcommNpuOptions();
  ASSERT_FALSE(options.HasValue());
  EXPECT_THAT(std::string(options.Error().Message()),
              testing::HasSubstr("LITERT_LM_QNN_GRAPH_PRIORITY"));
  EXPECT_THAT(std::string(options.Error().Message()),
              testing::HasSubstr("priority_that_does_not_exist"));
}

TEST(QualcommNpuOptionsTest, UsesDefaultVtcmSizeWhenUnset) {
  ScopedEnvVar scoped_env(kVtcmSizeEnv, std::nullopt);
  auto options = CreateDefaultQualcommNpuOptions();
  ASSERT_TRUE(options.HasValue()) << options.Error();
  EXPECT_EQ(options->GetVtcmSize(), 0);
}

TEST(QualcommNpuOptionsTest, UsesDefaultNumHvxThreadsWhenUnset) {
  ScopedEnvVar scoped_env(kNumHvxThreadsEnv, std::nullopt);
  auto options = CreateDefaultQualcommNpuOptions();
  ASSERT_TRUE(options.HasValue()) << options.Error();
  EXPECT_EQ(options->GetNumHvxThreads(), 0);
}

TEST(QualcommNpuOptionsTest, UsesVtcmSizeFromEnv) {
  ScopedEnvVar scoped_env(kVtcmSizeEnv, std::string("4"));
  auto options = CreateDefaultQualcommNpuOptions();
  ASSERT_TRUE(options.HasValue()) << options.Error();
  EXPECT_EQ(options->GetVtcmSize(), 4);
}

TEST(QualcommNpuOptionsTest, RejectsInvalidVtcmSizeFromEnv) {
  ScopedEnvVar scoped_env(kVtcmSizeEnv, std::string("four_mb"));
  auto options = CreateDefaultQualcommNpuOptions();
  ASSERT_FALSE(options.HasValue());
  EXPECT_THAT(std::string(options.Error().Message()),
              testing::HasSubstr("LITERT_LM_QNN_VTCM_SIZE_MB"));
  EXPECT_THAT(std::string(options.Error().Message()),
              testing::HasSubstr("four_mb"));
}

TEST(QualcommNpuOptionsTest, UsesNumHvxThreadsFromEnv) {
  ScopedEnvVar scoped_env(kNumHvxThreadsEnv, std::string("2"));
  auto options = CreateDefaultQualcommNpuOptions();
  ASSERT_TRUE(options.HasValue()) << options.Error();
  EXPECT_EQ(options->GetNumHvxThreads(), 2);
}

TEST(QualcommNpuOptionsTest, RejectsInvalidNumHvxThreadsFromEnv) {
  ScopedEnvVar scoped_env(kNumHvxThreadsEnv, std::string("two"));
  auto options = CreateDefaultQualcommNpuOptions();
  ASSERT_FALSE(options.HasValue());
  EXPECT_THAT(std::string(options.Error().Message()),
              testing::HasSubstr("LITERT_LM_QNN_NUM_HVX_THREADS"));
  EXPECT_THAT(std::string(options.Error().Message()),
              testing::HasSubstr("two"));
}

TEST(QualcommNpuOptionsTest, CreatesLiteRtOptionsForGpuExecution) {
  auto options = CreateDefaultQualcommGpuLiteRtOptions();
  ASSERT_TRUE(options.HasValue()) << options.Error();

  auto accelerators = options->GetHardwareAccelerators();
  ASSERT_TRUE(accelerators.HasValue()) << accelerators.Error();
  EXPECT_EQ(*accelerators,
            static_cast<LiteRtHwAcceleratorSet>(
                ::litert::HwAccelerators::kNpu));

  auto qualcomm_options = options->GetQualcommOptions();
  ASSERT_TRUE(qualcomm_options.HasValue()) << qualcomm_options.Error();
  EXPECT_EQ(qualcomm_options->GetLogLevel(),
            ::litert::qualcomm::QualcommOptions::LogLevel::kInfo);
  EXPECT_EQ(qualcomm_options->GetBackend(),
            ::litert::qualcomm::QualcommOptions::Backend::kGpu);
}

TEST(QualcommNpuOptionsTest, CreatesQualcommOptionsForGpuExecution) {
  auto options = CreateDefaultQualcommGpuOptions();
  ASSERT_TRUE(options.HasValue()) << options.Error();
  EXPECT_EQ(options->GetLogLevel(),
            ::litert::qualcomm::QualcommOptions::LogLevel::kInfo);
  EXPECT_EQ(options->GetBackend(),
            ::litert::qualcomm::QualcommOptions::Backend::kGpu);
}

TEST(QualcommNpuOptionsTest, ConfiguresExistingLiteRtOptionsForNpuExecution) {
  auto options = ::litert::Options::Create();
  ASSERT_TRUE(options.HasValue()) << options.Error();

  auto status = ConfigureDefaultQualcommNpuLiteRtOptions(*options);
  ASSERT_TRUE(status.HasValue()) << status.Error();

  auto accelerators = options->GetHardwareAccelerators();
  ASSERT_TRUE(accelerators.HasValue()) << accelerators.Error();
  EXPECT_EQ(*accelerators,
            static_cast<LiteRtHwAcceleratorSet>(
                ::litert::HwAccelerators::kNpu));
}

TEST(QualcommNpuOptionsTest, ConfiguresExistingLiteRtOptionsForGpuExecution) {
  auto options = ::litert::Options::Create();
  ASSERT_TRUE(options.HasValue()) << options.Error();

  auto status = ConfigureDefaultQualcommGpuLiteRtOptions(*options);
  ASSERT_TRUE(status.HasValue()) << status.Error();

  auto accelerators = options->GetHardwareAccelerators();
  ASSERT_TRUE(accelerators.HasValue()) << accelerators.Error();
  EXPECT_EQ(*accelerators,
            static_cast<LiteRtHwAcceleratorSet>(
                ::litert::HwAccelerators::kNpu));

  auto qualcomm_options = options->GetQualcommOptions();
  ASSERT_TRUE(qualcomm_options.HasValue()) << qualcomm_options.Error();
  EXPECT_EQ(qualcomm_options->GetBackend(),
            ::litert::qualcomm::QualcommOptions::Backend::kGpu);
}

}  // namespace
}  // namespace litert::lm
