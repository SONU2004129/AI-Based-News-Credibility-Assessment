$ppt = New-Object -ComObject PowerPoint.Application
try {
    $fullPath = (Get-Item "NTCC_Presentation_Final\NTCC-GUIDELINE-ppt.ppt").FullName
    $pres = $ppt.Presentations.Open($fullPath, [Microsoft.Office.Core.MsoTriState]::msoTrue, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse)
    
    $outDir = (Get-Item "NTCC_Presentation_Final").FullName
    
    for ($i = 1; $i -le $pres.Slides.Count; $i++) {
        $slide = $pres.Slides.Item($i)
        $imgPath = "$outDir\guideline_slide_$i.png"
        $slide.Export($imgPath, "PNG", 1920, 1080)
        Write-Output "Exported slide $i to $imgPath"
    }
    
    $pres.Close()
} catch {
    Write-Output ("Error: " + $_.Exception.Message)
} finally {
    $ppt.Quit()
}
