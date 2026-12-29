param(
    [ValidateSet("all", "claude", "codex", "cursor", "antigravity")]
    [string]$Target = "all"
)

$ErrorActionPreference = "Stop"
$RepoUrl = if ($env:AETHER_REPO_URL) { $env:AETHER_REPO_URL } else { "https://github.com/Fameboyq/AetherSkills.git" }
$TmpDir = Join-Path ([System.IO.Path]::GetTempPath()) ("AetherSkills_" + [System.Guid]::NewGuid().ToString("N"))

try {
    Write-Host "[AetherSkills] Cloning $RepoUrl ..." -ForegroundColor Cyan
    git clone --depth 1 $RepoUrl $TmpDir | Out-Null

    $Destinations = @()
    switch ($Target) {
        "claude"      { $Destinations += Join-Path $HOME ".claude\skills" }
        "codex"       { $Destinations += Join-Path $HOME ".agents\skills" }
        "cursor"      { $Destinations += Join-Path $HOME ".cursor\skills" }
        "antigravity" { $Destinations += Join-Path $HOME ".gemini\config\skills" }
        "all" {
            $Destinations += @(
                (Join-Path $HOME ".claude\skills"),
                (Join-Path $HOME ".agents\skills"),
                (Join-Path $HOME ".cursor\skills"),
                (Join-Path $HOME ".gemini\config\skills")
            )
        }
    }

    $SkillDirs = Get-ChildItem (Join-Path $TmpDir "skills") -Directory
    foreach ($Dest in $Destinations) {
        New-Item -ItemType Directory -Force -Path $Dest | Out-Null
        foreach ($Skill in $SkillDirs) {
            $TargetDir = Join-Path $Dest $Skill.Name
            if (Test-Path $TargetDir) { Remove-Item -Recurse -Force $TargetDir }
            Copy-Item -Recurse -Force $Skill.FullName $TargetDir
            Write-Host "  -> Installed $($Skill.Name) to $TargetDir" -ForegroundColor Green
        }
    }
    Write-Host "[AetherSkills] Done! Restart your AI agent to activate aether-cut, aether-design, and aether-ship." -ForegroundColor Cyan
}
finally {
    if (Test-Path $TmpDir) { Remove-Item -Recurse -Force $TmpDir }
}
