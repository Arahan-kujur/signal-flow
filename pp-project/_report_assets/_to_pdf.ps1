$dir = "C:\Users\Noah\Projects\pp\ARAHAN KUJUR_Personal Project -20260907T043103Z-1-001\ARAHAN KUJUR_Personal Project\Criterion C - Reflecting"
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$w.DisplayAlerts = 0
try {
    foreach ($n in @("AK_PP Report", "AK Bibliography")) {
        $d = $w.Documents.Open("$dir\$n.docx", $false, $true)
        $d.SaveAs2("$dir\$n.pdf", 17)
        $d.Close($false)
    }
}
finally {
    $w.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($w) | Out-Null
}
python -c "import fitz; d=r'$dir'; [print(n, fitz.open(d + '\\' + n + '.pdf').page_count, 'pages') for n in ('AK_PP Report', 'AK Bibliography')]"
