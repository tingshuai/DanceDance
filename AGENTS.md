# Project build instructions

- After every source-code or project-configuration change, rebuild the affected application before considering the work complete. Do not stop after editing source files.
- For Windows changes, publish the executable with `dotnet publish windows/DesktopDance.csproj -c Release -r win-x64 --self-contained true -p:PublishSingleFile=true -p:IncludeNativeLibrariesForSelfExtract=true -p:EnableCompressionInSingleFile=true` and update `D:\CodexData\CodexDownloads\DanceDesktop-publish`.
- For macOS changes, run `./build.sh` on a compatible macOS host. If that host is unavailable, state that the macOS build could not be produced.
- Report the build result in the final response. If the build fails, keep diagnosing and fixing it before finishing.
