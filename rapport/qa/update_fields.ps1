# Met à jour les champs (TDM, listes, numéros) via Word et exporte un PDF de contrôle.
# Travaille sur une copie locale (hors OneDrive), journalise chaque étape, puis recopie le résultat.
$src  = (Resolve-Path (Join-Path $PSScriptRoot "..\Rapport_IoT_Security_Lab.docx")).Path
$work = Join-Path $env:TEMP "rapport_iot_work.docx"
$pdfW = Join-Path $env:TEMP "rapport_iot_work.pdf"
$log  = Join-Path $PSScriptRoot "update_fields.log"
function Log($m) { "$(Get-Date -Format HH:mm:ss) $m" | Out-File -Append -Encoding utf8 $log }
"" | Out-File -Encoding utf8 $log
Copy-Item $src $work -Force
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$w.DisplayAlerts = 0
$w.ScreenUpdating = $false
$w.Options.CheckGrammarAsYouType = $false
$w.Options.CheckSpellingAsYouType = $false
try {
    Log "open"
    $d = $w.Documents.Open($work, $false, $false, $false)
    Log "opened"
    $n = $d.TablesOfContents.Count
    for ($i = 1; $i -le $n; $i++) { $d.TablesOfContents.Item($i).Update() | Out-Null; Log "toc $i updated" }
    $d.Fields.Update() | Out-Null
    Log "fields updated"
    for ($i = 1; $i -le $n; $i++) { $d.TablesOfContents.Item($i).UpdatePageNumbers() | Out-Null }
    Log "page numbers updated"
    $pages = $d.ComputeStatistics(2)
    Log "pages=$pages"
    $d.Save()
    Log "saved"
    $d.SaveAs2([string]$pdfW, 17)
    Log "pdf exported"
    $d.Close()
} catch { Log "ERROR $_" } finally { $w.Quit() }
Copy-Item $work $src -Force
Copy-Item $pdfW (Join-Path $PSScriptRoot "Rapport_IoT_Security_Lab.pdf") -Force
Log "copied back"
