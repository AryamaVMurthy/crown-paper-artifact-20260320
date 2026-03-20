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

#ifndef THIRD_PARTY_ODML_LITERT_LM_RUNTIME_EXECUTOR_HYBRID_CPU_CACHE_UTIL_H_
#define THIRD_PARTY_ODML_LITERT_LM_RUNTIME_EXECUTOR_HYBRID_CPU_CACHE_UTIL_H_

#include <string>

#include "absl/status/statusor.h"  // from @com_google_absl
#include "absl/strings/string_view.h"  // from @com_google_absl
#include "litert/cc/litert_expected.h"  // from @litert
#include "litert/cc/litert_options.h"  // from @litert
#include "runtime/executor/llm_executor_settings.h"

namespace litert::lm {

absl::StatusOr<std::string> BuildHybridCpuHelperWeightCachePath(
    const LlmExecutorSettings& executor_settings,
    absl::string_view helper_label);

::litert::Expected<void> ApplyHybridCpuHelperWeightCache(
    const LlmExecutorSettings& executor_settings,
    absl::string_view helper_label, ::litert::Options& options);

}  // namespace litert::lm

#endif  // THIRD_PARTY_ODML_LITERT_LM_RUNTIME_EXECUTOR_HYBRID_CPU_CACHE_UTIL_H_
