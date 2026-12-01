// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Clarke Yoursa Tee
// Zenodo DOI: 10.5281/zenodo.23378305 (https://doi.org/10.5281/zenodo.23378305)

import Foundation
import MLX
import MLXHuggingFace
import MLXLLM
import MLXLMCommon
import MLXNN

/// Loads a local Sovereign Brain MLX directory, applies ``Levers``, streams
/// tokens, and reports prefill / generation tokens-per-second plus peak memory.
///
/// API names cited from the local clones (2026-12-01):
/// - ModelConfiguration(directory:): mlx-swift-lm/Libraries/MLXLMCommon/ModelConfiguration.swift:188-211
/// - loadModelContainer(from:using:id:): mlx-swift-lm/Libraries/MLXLMCommon/ModelFactory.swift:468-475
///   (`loadModel(from:using:id:)` at :423 returns ModelContext, not ModelContainer)
/// - LLMModelFactory.shared.loadContainer(from:using:): ModelFactory.swift:254-263
/// - LLMModelFactory.shared: mlx-swift-lm/Libraries/MLXLLM/LLMModelFactory.swift:735
/// - #hubDownloader() / #huggingFaceTokenizerLoader():
///   mlx-swift-lm/Libraries/MLXHuggingFaceMacros/HuggingFaceIntegrationMacros.swift
///   and mlx-swift-examples/Tools/llm-tool/LLMTool.swift:40-64
/// - ChatSession(_:instructions:generateParameters:):
///   mlx-swift-lm/Libraries/MLXLMCommon/ChatSession.swift:564-594
///   (`streamResponse(to:generateParameters:)` does not exist; parameters are
///   set at construction. streamResponse(to:) is ChatSession.swift:1012)
/// - ChatSession.streamDetails(to:): ChatSession.swift:1053 — yields Generation
///   cases including .chunk and .info(GenerateCompletionInfo)
/// - GenerateCompletionInfo.promptTokensPerSecond / tokensPerSecond:
///   Evaluate.swift (GenerateCompletionInfo)
/// - Memory.cacheLimit / memoryLimit / peakMemory / snapshot():
///   mlx-swift/Source/MLX/Memory.swift; llm-tool MemoryArguments at
///   mlx-swift-examples/Tools/llm-tool/LLMTool.swift:247-270
/// - MLXNN.quantize(model:groupSize:bits:): mlx-swift/Source/MLXNN/Quantized.swift:65
/// - UserInput(prompt:): mlx-swift-lm/Libraries/MLXLMCommon/UserInput.swift:486
public struct InferenceRunner: Sendable {
    /// Default directory name for a locally exported Sovereign Brain MLX folder.
    public static let defaultModelDirectoryName = "SovereignBrain"

    /// Environment variable that overrides the local model directory.
    public static let modelPathEnvironmentKey = "SOVEREIGN_BRAIN_MODEL_PATH"

    public var modelDirectory: URL
    public var levers: Levers
    public var systemPrompt: String?

    public init(
        modelDirectory: URL? = nil,
        levers: Levers = .preset(.balanced),
        systemPrompt: String? = nil
    ) {
        if let modelDirectory {
            self.modelDirectory = modelDirectory
        } else if let env = ProcessInfo.processInfo.environment[
            InferenceRunner.modelPathEnvironmentKey], !env.isEmpty
        {
            self.modelDirectory = URL(filePath: env)
        } else {
            self.modelDirectory = URL(filePath: InferenceRunner.defaultModelDirectoryName)
        }
        self.levers = levers
        self.systemPrompt = systemPrompt
    }

    /// Apply cache / memory caps from the levers. Called before weights load.
    public func applyMemoryLimits() {
        Memory.cacheLimit = levers.cacheLimitBytes
        Memory.memoryLimit = levers.memoryLimitBytes
        // Setter resets the peak counter (the assigned value is ignored).
        Memory.peakMemory = 0
    }

    /// Load weights from ``modelDirectory`` and optionally re-quantize unquantized layers.
    public func loadContainer() async throws -> ModelContainer {
        applyMemoryLimits()
        let container = try await LLMModelFactory.shared.loadContainer(
            from: modelDirectory,
            using: #huggingFaceTokenizerLoader()
        )
        await container.update { context in
            quantize(
                model: context.model,
                groupSize: levers.weightGroupSize,
                bits: levers.weightBits
            )
        }
        return container
    }

    /// Load a Hub model id when a local directory is not being used.
    public func loadContainer(hubID: String) async throws -> ModelContainer {
        applyMemoryLimits()
        let container = try await loadModelContainer(
            from: #hubDownloader(),
            using: #huggingFaceTokenizerLoader(),
            id: hubID
        )
        await container.update { context in
            quantize(
                model: context.model,
                groupSize: levers.weightGroupSize,
                bits: levers.weightBits
            )
        }
        return container
    }

    public struct TurnResult: Sendable {
        public var text: String
        public var promptTokensPerSecond: Double
        public var tokensPerSecond: Double
        public var promptTokenCount: Int
        public var generationTokenCount: Int
        public var peakMemoryBytes: Int
        public var completion: GenerateCompletionInfo
    }

    /// Stream one prompt through `ChatSession.streamDetails(to:)`, printing
    /// chunks, and return tokens/s plus peak memory from the completion info
    /// and `Memory.peakMemory`.
    public func run(
        prompt: String,
        container: ModelContainer,
        onChunk: (@Sendable (String) -> Void)? = nil
    ) async throws -> TurnResult {
        let session = ChatSession(
            container,
            instructions: systemPrompt,
            generateParameters: levers.generateParameters
        )
        var text = ""
        var completion: GenerateCompletionInfo?
        for try await item in session.streamDetails(to: prompt) {
            switch item {
            case .chunk(let chunk):
                text += chunk
                onChunk?(chunk)
            case .info(let info):
                completion = info
            default:
                break
            }
        }
        guard let completion else {
            throw RunnerError.missingCompletionInfo
        }
        return TurnResult(
            text: text,
            promptTokensPerSecond: completion.promptTokensPerSecond,
            tokensPerSecond: completion.tokensPerSecond,
            promptTokenCount: completion.promptTokenCount,
            generationTokenCount: completion.generationTokenCount,
            peakMemoryBytes: Memory.peakMemory,
            completion: completion
        )
    }

    public enum RunnerError: Error, Sendable {
        case missingCompletionInfo
    }
}
