$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $fullPath = (Get-Item "DEMO\NTCC-WPR-FORMAT (1) (2).doc").FullName
    $doc = $word.Documents.Open($fullPath)
    $text = $doc.Content.Text
    [System.IO.File]::WriteAllText("DEMO\ntcc_wpr_format_extracted.txt", $text, [System.Text.Encoding]::UTF8)
    
    # Save as pdf to inspect visual formatting
    $pdfPath = (Get-Item "DEMO").FullName + "\NTCC-WPR-FORMAT.pdf"
    $doc.SaveAs([ref]$pdfPath, [ref]17) # 17 = wdFormatPDF
    
    Write-Output "Successfully extracted text and created NTCC-WPR-FORMAT.pdf"
    $doc.Close([ref]$false)
} catch {
    Write-Output ("Error: " + $_.Exception.Message)
} finally {
    $word.Quit()
}
