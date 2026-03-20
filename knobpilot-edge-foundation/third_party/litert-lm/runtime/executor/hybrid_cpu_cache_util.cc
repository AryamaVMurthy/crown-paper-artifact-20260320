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

#include <string>

#include "absl/status/status.h"  // from @com_google_absl
#include "absl/strings/str_cat.h"  // from @com_google_absl
#include "litert/cc/litert_macros.h"  // from @litert
#include "runtime/util/file_util.h"

namespace litert::lm {

namespace {

absl::Status ValidateHelperLabel(absl::string_view helper_label) {
  if (helper_label.empty()) {
    return absl::InvalidArgumentError("helper_label must not be empty.");
  }
  return absl::OkStatus();
}

}  // namespace

absl::StatusOr<std::string> BuildHybridCpuHelperWeightCachePath(
    const LlmExecutorSettings& executor_settings,
    absl::string_view helper_label) {
  if (absl::Status status = ValidateHelperLabel(helper_label); !status.ok()) {
    return status;
  }

  if (executor_settings.GetCacheDir() == ":nocache") {
    return absl::InvalidArgumentError("Cache is explicitly disabled.");
  }

  const std::string model_path(
      executor_settings.GetModelAssets().GetPath().value_or(""));
  if (model_path.empty()) {
    return absl::InvalidArgumentError(
        "Helper cache path cannot be computed without a model path.");
  }

  const std::string suffix =
      absl::StrCat(".", helper_label, ".xnnpack_cache");
  if (executor_settings.GetCacheDir().empty()) {
    return absl::StrCat(model_path, suffix);
  }

  return JoinPath(executor_settings.GetCacheDir(),
                  absl::StrCat(Basename(model_path), suffix));
}

::litert::Expected<void> ApplyHybridCpuHelperWeightCache(
    const LlmExecutorSettings& executor_settings,
    absl::string_view helper_label, ::litert::Options& options) {
  if (executor_settings.GetCacheDir() == ":nocache") {
    return {};
  }

  LITERT_ASSIGN_OR_RETURN(
      std::string cache_path,
      BuildHybridCpuHelperWeightCachePath(executor_settings, helper_label));
  LITERT_ASSIGN_OR_RETURN(auto& cpu_options, options.GetCpuOptions());
  LITERT_RETURN_IF_ERROR(
      cpu_options.SetXNNPackWeightCachePath(cache_path.c_str()));
  return {};
}

}  // namespace litert::lm
