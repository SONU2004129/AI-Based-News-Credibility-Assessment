$ppt = New-Object -ComObject PowerPoint.Application
try {
    $fullPath = (Get-Item "NTCC_Presentation_Final\NTCC-GUIDELINE-ppt.ppt").FullName
    $pres = $ppt.Presentations.Open($fullPath, [Microsoft.Office.Core.MsoTriState]::msoTrue, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse)
    
    for ($i = 1; $i -le $pres.Slides.Count; $i++) {
        Write-Output ("=== Slide " + $i + " Shapes ===")
        $s = $pres.Slides.Item($i)
        foreach ($shape in $s.Shapes) {
            $txt = ""
            if ($shape.HasTextFrame) {
                if ($shape.TextFrame.HasText) {
                    $txt = $shape.TextFrame.TextRange.Text.Replace("`r`n", " ")
                }
            }
            $len = [Math]::Min(60, $txt.Length)
            $sub = if ($len -gt 0) { $txt.Substring(0, $len) } else { "" }
            Write-Output ("  Shape: " + $shape.Name + " | Left: " + $shape.Left + " Top: " + $shape.Top + " W: " + $shape.Width + " H: " + $shape.Height + " | Text: " + $sub)
        }
    }
    $pres.Close()
} finally {
    $ppt.Quit()
}
