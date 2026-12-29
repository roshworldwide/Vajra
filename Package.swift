// swift-tools-version: 6.2
import PackageDescription

let package = Package(
    name: "CodeMastery",
    platforms: [.macOS(.v15)],
    products: [
        .executable(name: "CodeMastery", targets: ["CodeMastery"]),
        .executable(name: "acceptance", targets: ["acceptance"]),
    ],
    targets: [
        .executableTarget(name: "cmguard", path: "Sources/cmguard"),
        .target(name: "MasteryCore", path: "Sources/MasteryCore",
                swiftSettings: [.swiftLanguageMode(.v6)],
                linkerSettings: [.linkedLibrary("sqlite3")]),
        .executableTarget(name: "CodeMastery", dependencies: ["MasteryCore"], path: "Sources/CodeMastery",
                          swiftSettings: [.swiftLanguageMode(.v6), .defaultIsolation(MainActor.self)]),
        .executableTarget(name: "acceptance", dependencies: ["MasteryCore"], path: "Sources/acceptance",
                          swiftSettings: [.swiftLanguageMode(.v6)]),
    ]
)
