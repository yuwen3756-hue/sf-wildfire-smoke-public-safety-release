param(
    [Parameter(Mandatory = $true)]
    [string]$PromptPath,

    [Parameter(Mandatory = $true)]
    [string]$Model,

    [string]$Message = "Follow the attached prompt exactly. Work silently and write the requested artifact.",

    [string]$Agent = "build"
)

$ErrorActionPreference = "Stop"

$resolvedPrompt = Resolve-Path -LiteralPath $PromptPath

# Use cmd.exe to bypass the PowerShell opencode.ps1 execution-policy shim.
# Do not pipe stdin: on OpenCode 1.17.x/Bun/Windows the `echo | opencode run`
# pattern can trigger an EEXIST failure while initializing the config directory.
cmd /c "opencode run `"$Message`" --model $Model --agent $Agent --dangerously-skip-permissions --no-replay -f `"$resolvedPrompt`""
