$ppt = New-Object -ComObject PowerPoint.Application
try {
    $fullPath = (Get-Item "NTCC_Presentation_Final\NTCC-GUIDELINE-ppt.ppt").FullName
    $pres = $ppt.Presentations.Open($fullPath, [Microsoft.Office.Core.MsoTriState]::msoTrue, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse)
    
    $outText = ""
    Write-Output ("Slides count: " + $pres.Slides.Count)
    
    for ($i = 1; $i -le $pres.Slides.Count; $i++) {
        $slide = $pres.Slides.Item($i)
        $outText += "=== SLIDE $i ===`r`n"
        foreach ($shape in $slide.Shapes) {
            if ($shape.HasTextFrame) {
                if ($shape.TextFrame.HasText) {
                    $outText += $shape.TextFrame.TextRange.Text + "`r`n"
                }
            }
        }
        $outText += "`r`n"
    }
    
    [System.IO.File]::WriteAllText("NTCC_Presentation_Final\guideline_extracted_text.txt", $outText, [System.Text.Encoding]::UTF8)
    Write-Output "Successfully extracted guideline text!"
    $pres.Close()
} catch {
    Write-Output ("Error: " + $_.Exception.Message)
} finally {
    $ppt.Quit()
}
