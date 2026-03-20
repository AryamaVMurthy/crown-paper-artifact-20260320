// Copyright 2025 The ODML Authors.
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
//
//      http://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
// See the License for the specific language governing permissions and
// limitations under the License.

#include "runtime/executor/hybrid_cpu_cache_util.h"

#include <gtest/gtest.h>
#include "absl/status/status.h"  // from @com_google_absl
#include "litert/cc/litert_options.h"  // from @litert
#include "runtime/util/test_utils.h"  // IWYU pragma: keep

namespace litert::lm {
namespace {

#if defined(_WIN32)
constexpr absl::string_view kPathToModel = "\\path\\to\\model1.tflite";
constexpr absl::string_view kCacheDir = "\\path\\to\\cache";
constexpr absl::string_view kExplicitCachePath =
    "\\path\\to\\cache\\model1.tflite.tf_lite_aux.xnnpack_cache";
constexpr absl::string_view kImplicitCachePath =
    "\\path\\to\\model1.tflite.tf_lite_aux.xnnpack_cache";
#else
constexpr absl::string_view kPathToModel = "/path/to/model1.tflite";
constexpr absl::string_view kCacheDir = "/path/to/cache";
constexpr absl::string_view kExplicitCachePath =
    "/path/to/cache/model1.tflite.tf_lite_aux.xnnpack_cache";
constexpr absl::string_view kImplicitCachePath =
    "/path/to/model1.tflite.tf_lite_aux.xnnpack_cache";
#endif

TEST(HybridCpuCacheUtilTest, BuildPathUsesExplicitCacheDir) {
  ASSERT_OK_AND_ASSIGN(auto model_assets, ModelAssets::Create(kPathToModel));
  ASSERT_OK_AND_ASSIGN(
      auto settings,
      LlmExecutorSettings::CreateDefault(model_assets, Backend::CPU));
  settings.SetCacheDir(std::string(kCacheDir));

  ASSERT_OK_AND_ASSIGN(
      auto cache_path,
      BuildHybridCpuHelperWeightCachePath(settings, "tf_lite_aux"));

  EXPECT_EQ(cache_path, kExplicitCachePath);
}

TEST(HybridCpuCacheUtilTest, BuildPathFallsBackToModelPath) {
  ASSERT_OK_AND_ASSIGN(auto model_assets, ModelAssets::Create(kPathToModel));
  ASSERT_OK_AND_ASSIGN(
      auto settings,
      LlmExecutorSettings::CreateDefault(model_assets, Backend::CPU));

  ASSERT_OK_AND_ASSIGN(
      auto cache_path,
      BuildHybridCpuHelperWeightCachePath(settings, "tf_lite_aux"));

  EXPECT_EQ(cache_path, kImplicitCachePath);
}

TEST(HybridCpuCacheUtilTest, BuildPathRejectsNoCache) {
  ASSERT_OK_AND_ASSIGN(auto model_assets, ModelAssets::Create(kPathToModel));
  ASSERT_OK_AND_ASSIGN(
      auto settings,
      LlmExecutorSettings::CreateDefault(model_assets, Backend::CPU));
  settings.SetCacheDir(":nocache");

  auto cache_path =
      BuildHybridCpuHelperWeightCachePath(settings, "tf_lite_aux");

  EXPECT_EQ(cache_path.status().code(), absl::StatusCode::kInvalidArgument);
}

TEST(HybridCpuCacheUtilTest, ApplySetsCpuWeightCachePath) {
  ASSERT_OK_AND_ASSIGN(auto model_assets, ModelAssets::Create(kPathToModel));
  ASSERT_OK_AND_ASSIGN(
      auto settings,
      LlmExecutorSettings::CreateDefault(model_assets, Backend::CPU));
  settings.SetCacheDir(std::string(kCacheDir));
  auto options = ::litert::Options::Create();
  ASSERT_TRUE(options.HasValue()) << options.Error();
  ASSERT_TRUE(
      options->SetHardwareAccelerators(::litert::HwAccelerators::kCpu)
          .HasValue());

  auto apply_result =
      ApplyHybridCpuHelperWeightCache(settings, "tf_lite_aux", *options);
  ASSERT_TRUE(apply_result.HasValue()) << apply_result.Error();
}

TEST(HybridCpuCacheUtilTest, ApplySkipsWhenCacheDisabled) {
  ASSERT_OK_AND_ASSIGN(auto model_assets, ModelAssets::Create(kPathToModel));
  ASSERT_OK_AND_ASSIGN(
      auto settings,
      LlmExecutorSettings::CreateDefault(model_assets, Backend::CPU));
  settings.SetCacheDir(":nocache");
  auto options = ::litert::Options::Create();
  ASSERT_TRUE(options.HasValue()) << options.Error();
  ASSERT_TRUE(
      options->SetHardwareAccelerators(::litert::HwAccelerators::kCpu)
          .HasValue());

  auto apply_result =
      ApplyHybridCpuHelperWeightCache(settings, "tf_lite_aux", *options);
  ASSERT_TRUE(apply_result.HasValue()) << apply_result.Error();
}

}  // namespace
}  // namespace litert::lm
