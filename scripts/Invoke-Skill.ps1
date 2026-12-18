<#
.SYNOPSIS
PowerShell runner for standalone skill repository ops-load-testing-k6-capacity.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/ops-load-testing-k6-capacity'
)

$ErrorActionPreference = 'Stop'
$SkillId = '446'
$SkillSlug = 'ops-load-testing-k6-capacity'
$RepoUrl = 'https://github.com/vbc-official/ops-load-testing-k6-capacity.git'

$RequiredInputs = @(
    @{ Field = 'Mục tiêu hiệu năng (SLO)'; Detail = 'Số lượng người dùng đồng thời (VUs) hoặc RPS kỳ vọng, ngưỡng độ trễ p95 (ví dụ < 500ms) và tỷ lệ lỗi (< 1%).' },
    @{ Field = 'Luồng nghiệp vụ trọng yếu'; Detail = 'Các kịch bản thật của người dùng (ví dụ: Trang chủ -> Xem chi tiết -> Đăng nhập -> Thêm giỏ -> Đặt hàng).' },
    @{ Field = 'Môi trường Staging tương ứng'; Detail = 'URL Staging, dữ liệu giả lập đủ lớn tương đương Production và tài khoản test.' },
    @{ Field = 'Hệ thống giám sát đi kèm'; Detail = 'Grafana/Prometheus/htop để quan sát CPU, RAM, DB Connections trong lúc bắn tải.' }
)
$Checklist = @(
    'Bộ kịch bản kiểm thử k6 (Smoke, Load, Stress) có checks và thresholds rõ ràng.',
    'Báo cáo kết quả đo (RPS, VUs tối đa, p95/p99 latency, tỷ lệ lỗi).',
    'Phân tích xác định nút thắt cổ chai (CPU, RAM, DB Pool, Slow Query, Network).',
    'Danh sách khuyến nghị tối ưu hoặc nâng cấp hạ tầng kèm kết quả đo lại sau tối ưu.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Kiểm thử chịu tải hệ thống bằng k6 và xác định ngưỡng nghẽn cổ chai'
            Category = 'Hạ tầng Cloud, VPS, DevOps & SecOps'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
