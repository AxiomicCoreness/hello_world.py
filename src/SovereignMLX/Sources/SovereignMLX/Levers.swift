// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Clarke Yoursa Tee
// Zenodo DOI: 10.5281/zenodo.23378305 (https://doi.org/10.5281/zenodo.23378305)

/// Speed and accuracy levers for local Sovereign Brain MLX inference.
///
/// This file has no MLX imports so the numeric presets can be compiled and
/// tested with the Swift 6.0.3 toolchain on Linux. Mapping onto
/// `GenerateParameters` / `PrefillParameters` / `Memory` lives in
/// `Levers+GenerateParameters.swift`.
///
/// API names cited from the local clones (2026-12-01):
/// - GenerateParameters fields: mlx-swift-lm/Libraries/MLXLMCommon/Evaluate.swift:164-476
///   (maxTokens, maxKVSize, kvBits, kvGroupSize, quantizedKVStart, temperature,
///   topP, repetitionPenalty, repetitionContextSize; prefillStepSize is
///   deprecated in favor of prefill.stepSize at Evaluate.swift:170-175)
/// - PrefillParameters.stepSize: mlx-swift-lm/Libraries/MLXLMCommon/PrefillParameters.swift:21
/// - Memory.cacheLimit / Memory.memoryLimit / Memory.peakMemory:
///   mlx-swift/Source/MLX/Memory.swift:203,251,286
///   (MLX.GPU.set(cacheLimit:) at GPU+Metal.swift:121-123 is deprecated and
///   forwards to Memory.cacheLimit)
/// - MLXNN.quantize(model:groupSize:bits:mode:): mlx-swift/Source/MLXNN/Quantized.swift:65-87

public struct Levers: Sendable, Equatable {
    public enum Preset: String, Sendable, CaseIterable {
        case speed
        case balanced
        case accuracy
    }

    /// Weight quantization bit width applied with `MLXNN.quantize(model:groupSize:bits:)`
    /// after load, for Linear/Embedding layers that are not already quantized.
    /// Lower bits shrink weights and usually raise tokens/s, at a quality cost.
    public var weightBits: Int

    /// Quantization group size for those weights (32 / 64 / 128).
    /// Larger groups compress more and are slightly cheaper; smaller groups
    /// keep more scale structure and usually improve accuracy.
    public var weightGroupSize: Int

    /// Cap on the key-value cache token window (`GenerateParameters.maxKVSize`).
    /// `nil` leaves the full context. A finite value uses a rotating cache and
    /// saves memory, at the risk of evicting earlier tokens.
    public var maxKVSize: Int?

    /// KV-cache quantization bits (`GenerateParameters.kvBits`). `nil` keeps a
    /// full-precision cache (higher accuracy, more memory). 4 or 8 bits cut
    /// cache memory and can raise decode speed on long contexts.
    public var kvBits: Int?

    /// Group size for KV-cache quantization (`GenerateParameters.kvGroupSize`,
    /// default in the API is 64). Same tradeoff as weight group size.
    public var kvGroupSize: Int

    /// Decode step at which quantized KV starts (`GenerateParameters.quantizedKVStart`).
    /// 0 quantizes from the first generated token; a later start keeps early
    /// tokens in higher precision.
    public var quantizedKVStart: Int

    /// Prefill chunk ceiling in tokens (`PrefillParameters.stepSize`).
    /// Smaller chunks lower peak memory and add more prefill forwards;
    /// `nil` lets the model use its default (512 on the generic path).
    public var prefillStepSize: Int?

    /// Maximum new tokens (`GenerateParameters.maxTokens`).
    public var maxTokens: Int?

    /// Sampling temperature (`GenerateParameters.temperature`, API default 0.6).
    /// 0 selects argmax (deterministic, often treated as the accuracy setting).
    /// Higher values explore more of the distribution and can feel faster to
    /// a reader but do not change the decode kernel much.
    public var temperature: Float

    /// Nucleus sampling (`GenerateParameters.topP`, API default 1.0 = off).
    /// Values below 1 truncate the tail, which can stabilize short, speedy replies.
    public var topP: Float

    /// Repetition penalty (`GenerateParameters.repetitionPenalty`).
    /// `nil` or 0 disables the processor. Values > 1 reduce loops, which helps
    /// long accurate answers and costs a small logits pass.
    public var repetitionPenalty: Float?

    /// Token window for the repetition penalty
    /// (`GenerateParameters.repetitionContextSize`, API default 20).
    public var repetitionContextSize: Int

    /// MLX buffer-cache cap in bytes (`Memory.cacheLimit`).
    /// A lower cap returns unused buffers sooner (less RSS); a higher cap can
    /// avoid reallocations on long runs.
    public var cacheLimitBytes: Int

    /// MLX allocator cap in bytes (`Memory.memoryLimit`).
    /// Allocations wait on scheduled work when the cap is exceeded.
    public var memoryLimitBytes: Int

    public init(
        weightBits: Int,
        weightGroupSize: Int,
        maxKVSize: Int?,
        kvBits: Int?,
        kvGroupSize: Int,
        quantizedKVStart: Int,
        prefillStepSize: Int?,
        maxTokens: Int?,
        temperature: Float,
        topP: Float,
        repetitionPenalty: Float?,
        repetitionContextSize: Int,
        cacheLimitBytes: Int,
        memoryLimitBytes: Int
    ) {
        self.weightBits = weightBits
        self.weightGroupSize = weightGroupSize
        self.maxKVSize = maxKVSize
        self.kvBits = kvBits
        self.kvGroupSize = kvGroupSize
        self.quantizedKVStart = quantizedKVStart
        self.prefillStepSize = prefillStepSize
        self.maxTokens = maxTokens
        self.temperature = temperature
        self.topP = topP
        self.repetitionPenalty = repetitionPenalty
        self.repetitionContextSize = repetitionContextSize
        self.cacheLimitBytes = cacheLimitBytes
        self.memoryLimitBytes = memoryLimitBytes
    }

    /// Built-in speed / balanced / accuracy presets.
    public static func preset(_ preset: Preset) -> Levers {
        switch preset {
        case .speed:
            // 4-bit weights, wide groups, quantized KV, short window: lower
            // memory and faster decode, less faithful generations.
            return Levers(
                weightBits: 4,
                weightGroupSize: 128,
                maxKVSize: 2048,
                kvBits: 4,
                kvGroupSize: 64,
                quantizedKVStart: 0,
                prefillStepSize: 256,
                maxTokens: 256,
                temperature: 0.7,
                topP: 0.9,
                repetitionPenalty: nil,
                repetitionContextSize: 20,
                cacheLimitBytes: 32 * 1024 * 1024,
                memoryLimitBytes: 2 * 1024 * 1024 * 1024
            )
        case .balanced:
            // API-default sampling (temperature 0.6, topP 1.0) with 6-bit
            // weights and 8-bit KV: the middle of the memory/quality range.
            return Levers(
                weightBits: 6,
                weightGroupSize: 64,
                maxKVSize: 4096,
                kvBits: 8,
                kvGroupSize: 64,
                quantizedKVStart: 0,
                prefillStepSize: 512,
                maxTokens: 512,
                temperature: 0.6,
                topP: 1.0,
                repetitionPenalty: nil,
                repetitionContextSize: 20,
                cacheLimitBytes: 128 * 1024 * 1024,
                memoryLimitBytes: 4 * 1024 * 1024 * 1024
            )
        case .accuracy:
            // 8-bit weights, tight groups, full-precision KV, greedy decoding.
            return Levers(
                weightBits: 8,
                weightGroupSize: 32,
                maxKVSize: 8192,
                kvBits: nil,
                kvGroupSize: 64,
                quantizedKVStart: 0,
                prefillStepSize: 512,
                maxTokens: 1024,
                temperature: 0.0,
                topP: 1.0,
                repetitionPenalty: 1.05,
                repetitionContextSize: 64,
                cacheLimitBytes: 512 * 1024 * 1024,
                memoryLimitBytes: 8 * 1024 * 1024 * 1024
            )
        }
    }
}
