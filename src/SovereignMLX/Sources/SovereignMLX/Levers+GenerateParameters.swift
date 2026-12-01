// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Clarke Yoursa Tee
// Zenodo DOI: 10.5281/zenodo.23378305 (https://doi.org/10.5281/zenodo.23378305)

import MLXLMCommon

/// Maps ``Levers`` onto the current mlx-swift-lm generate API.
///
/// Cited from:
/// - GenerateParameters.init: mlx-swift-lm/Libraries/MLXLMCommon/Evaluate.swift:286-329
/// - PrefillParameters.init(stepSize:): mlx-swift-lm/Libraries/MLXLMCommon/PrefillParameters.swift:73-83
extension Levers {
    /// `GenerateParameters` for this lever set. Uses `prefill: PrefillParameters(stepSize:)`
    /// rather than the deprecated `prefillStepSize:` initializer
    /// (Evaluate.swift:381-416).
    public var generateParameters: GenerateParameters {
        GenerateParameters(
            maxTokens: maxTokens,
            maxKVSize: maxKVSize,
            kvBits: kvBits,
            kvGroupSize: kvGroupSize,
            quantizedKVStart: quantizedKVStart,
            temperature: temperature,
            topP: topP,
            repetitionPenalty: repetitionPenalty,
            repetitionContextSize: repetitionContextSize,
            prefill: PrefillParameters(stepSize: prefillStepSize)
        )
    }
}
