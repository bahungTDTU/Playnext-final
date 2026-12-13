$ErrorActionPreference = 'Stop'
$reportFile = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../Playnext_Final_TDTU_FIT_EN.docx')).Path
$reportPdf = [IO.Path]::ChangeExtension($reportFile,'pdf')
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $report = $word.Documents.Open($reportFile,$false,$false)
    $report.Repaginate()
    [void]$report.Fields.Update()
    foreach ($contents in $report.TablesOfContents) { $contents.Update() }
    $report.Repaginate()
    [void]$report.Fields.Update()
    $report.Save()
    $report.ExportAsFixedFormat($reportPdf,17,$false,0,0,1,1,0,$true,$true,1)
    Write-Output ('Word pages: ' + $report.ComputeStatistics(2))
} finally {
    if ($report) { $report.Close(0) }
    $word.Quit()
}
