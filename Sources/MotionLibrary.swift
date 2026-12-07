import Foundation

/// User-imported clips live outside the app bundle; audio uses the same action ID and extension.
enum MotionLibrary {
    static let builtinID = "basketball-motion"
    static let audioExtensions = ["mp3", "wav", "m4a", "aiff", "caf"]

    static var ids: [String] {
        let imported = (try? FileManager.default.contentsOfDirectory(at: AppPaths.motionsDir, includingPropertiesForKeys: nil)) ?? []
        return ([builtinID] + imported.filter { $0.pathExtension.lowercased() == "json" }.map { $0.deletingPathExtension().lastPathComponent })
            .uniqued().sorted { a, b in a == builtinID || (b != builtinID && a.localizedCaseInsensitiveCompare(b) == .orderedAscending) }
    }

    static func clipURL(for id: String) -> URL? {
        let imported = AppPaths.motionsDir.appendingPathComponent("\(id).json")
        if FileManager.default.fileExists(atPath: imported.path) { return imported }
        if id == builtinID { return Bundle.main.url(forResource: builtinID, withExtension: "json") }
        return nil
    }

    static func audioURL(for id: String) -> URL? {
        for ext in audioExtensions {
            let u = AppPaths.motionsDir.appendingPathComponent("\(id).\(ext)")
            if FileManager.default.fileExists(atPath: u.path) { return u }
        }
        return nil
    }

    static func importClip(_ source: URL) throws -> String {
        // Keep the action's visible name tied to the source filename. The ID is
        // also the basename used to pair its audio file.
        let base = source.deletingPathExtension().lastPathComponent
        var id = base
        var suffix = 2
        while id.caseInsensitiveCompare(builtinID) == .orderedSame || FileManager.default.fileExists(atPath: AppPaths.motionsDir.appendingPathComponent("\(id).json").path) {
            id = "\(base)-\(suffix)"
            suffix += 1
        }
        let destination = AppPaths.motionsDir.appendingPathComponent("\(id).json")
        try FileManager.default.copyItem(at: source, to: destination)
        return id
    }

    static func importAudio(_ source: URL, for id: String) throws {
        let destination = AppPaths.motionsDir.appendingPathComponent("\(id).\(source.pathExtension.lowercased())")
        if source.standardizedFileURL == destination.standardizedFileURL { return }
        for ext in audioExtensions {
            let old = AppPaths.motionsDir.appendingPathComponent("\(id).\(ext)")
            try? FileManager.default.removeItem(at: old)
        }
        try FileManager.default.copyItem(at: source, to: destination)
    }

}

private extension Array where Element == String {
    func uniqued() -> [String] { var seen = Set<String>(); return filter { seen.insert($0).inserted } }
}
