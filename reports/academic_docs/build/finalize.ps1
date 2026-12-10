# Open a .docx in Microsoft Word, update the table of contents and all fields, save the result to
# a new file and export a PDF copy for inspection. Pass Windows-style absolute paths.
# Usage: powershell -File finalize.ps1 -Docx <in.docx> -Out <out.docx> -Pdf <out.pdf>
param([Parameter(Mandatory = $true)][string]$Docx, [Parameter(Mandatory = $true)][string]$Out,
      [Parameter(Mandatory = $true)][string]$Pdf)
$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($Docx, $false, $false, $false)
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    $doc.Fields.Update() | Out-Null
    foreach ($toc in $doc.TablesOfContents) { $toc.UpdatePageNumbers() }
    $doc.SaveAs2($Out, 16)               # 16 = wdFormatDocumentDefault (.docx)
    $doc.ExportAsFixedFormat($Pdf, 17)   # 17 = wdExportFormatPDF
    Write-Output ("pages=" + $doc.ComputeStatistics(2))
    $doc.Close($false)
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
