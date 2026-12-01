// swift-tools-version: 6.2
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Clarke Yoursa Tee
// Zenodo DOI: 10.5281/zenodo.23378305 (https://doi.org/10.5281/zenodo.23378305)
//
// mlx-swift-lm 3.33.0 declares tools 6.2. This box only has Swift 6.0.3, so
// `swift build` is not expected to succeed here.
//
// MLXLLM / MLXLMCommon lived under mlx-swift-examples/Libraries until they
// moved to https://github.com/ml-explore/mlx-swift-lm (see
// /workspace/mlx-swift-examples/README.md). The examples Xcode project pins
// mlx-swift-lm from 3.31.3 (mlx-swift-examples.xcodeproj/project.pbxproj).
// Latest release tag checked 2026-12-01: 3.33.0.
// mlx-swift latest release tag: 0.33.0.

import PackageDescription

let package = Package(
    name: "SovereignMLX",
    platforms: [
        .macOS(.v14),
        .iOS(.v17),
    ],
    products: [
        .library(name: "SovereignMLX", targets: ["SovereignMLX"]),
    ],
    dependencies: [
        .package(url: "https://github.com/ml-explore/mlx-swift-lm.git", exact: "3.33.0"),
        .package(url: "https://github.com/ml-explore/mlx-swift", exact: "0.33.0"),
    ],
    targets: [
        .target(
            name: "SovereignMLX",
            dependencies: [
                .product(name: "MLXLLM", package: "mlx-swift-lm"),
                .product(name: "MLXLMCommon", package: "mlx-swift-lm"),
                .product(name: "MLXHuggingFace", package: "mlx-swift-lm"),
                .product(name: "MLX", package: "mlx-swift"),
                .product(name: "MLXNN", package: "mlx-swift"),
            ]
        ),
        .testTarget(
            name: "SovereignMLXTests",
            dependencies: ["SovereignMLX"]
        ),
    ]
)
