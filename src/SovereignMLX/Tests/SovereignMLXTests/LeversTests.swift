// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Clarke Yoursa Tee
// Zenodo DOI: 10.5281/zenodo.23378305 (https://doi.org/10.5281/zenodo.23378305)

import Testing
@testable import SovereignMLX

@Suite("Levers presets")
struct LeversTests {
    @Test("speed / balanced / accuracy hold the documented numeric values")
    func presetValues() {
        let speed = Levers.preset(.speed)
        #expect(speed.weightBits == 4)
        #expect(speed.weightGroupSize == 128)
        #expect(speed.maxKVSize == 2048)
        #expect(speed.kvBits == 4)
        #expect(speed.kvGroupSize == 64)
        #expect(speed.quantizedKVStart == 0)
        #expect(speed.prefillStepSize == 256)
        #expect(speed.maxTokens == 256)
        #expect(speed.temperature == 0.7)
        #expect(speed.topP == 0.9)
        #expect(speed.repetitionPenalty == nil)
        #expect(speed.repetitionContextSize == 20)
        #expect(speed.cacheLimitBytes == 32 * 1024 * 1024)
        #expect(speed.memoryLimitBytes == 2 * 1024 * 1024 * 1024)

        let balanced = Levers.preset(.balanced)
        #expect(balanced.weightBits == 6)
        #expect(balanced.weightGroupSize == 64)
        #expect(balanced.maxKVSize == 4096)
        #expect(balanced.kvBits == 8)
        #expect(balanced.temperature == 0.6)
        #expect(balanced.topP == 1.0)
        #expect(balanced.repetitionPenalty == nil)
        #expect(balanced.prefillStepSize == 512)
        #expect(balanced.maxTokens == 512)

        let accuracy = Levers.preset(.accuracy)
        #expect(accuracy.weightBits == 8)
        #expect(accuracy.weightGroupSize == 32)
        #expect(accuracy.maxKVSize == 8192)
        #expect(accuracy.kvBits == nil)
        #expect(accuracy.temperature == 0.0)
        #expect(accuracy.topP == 1.0)
        #expect(accuracy.repetitionPenalty == 1.05)
        #expect(accuracy.repetitionContextSize == 64)
        #expect(accuracy.maxTokens == 1024)

        #expect(Levers.Preset.allCases == [.speed, .balanced, .accuracy])
        #expect(speed != balanced)
        #expect(balanced != accuracy)
    }
}
