# Abre el libro en Excel, calcula las formulas, lo guarda y exporta el PDF.
param([Parameter(Mandatory)][string]$Libro, [Parameter(Mandatory)][string]$Pdf)
$ErrorActionPreference = 'Stop'
$excel = New-Object -ComObject Excel.Application
$mapa, $separadores = $excel.MapPaperSize, $excel.UseSystemSeparators
try {
    $excel.Visible = $false
    $excel.DisplayAlerts = $false
    $excel.MapPaperSize = $false    # respeta A4 y A3 aunque la impresora use otro papel
    # Coma decimal, para que los numeros coincidan con el texto en espanol.
    $excel.UseSystemSeparators = $false
    $excel.DecimalSeparator = ','
    $excel.ThousandsSeparator = '.'
    $wb = $excel.Workbooks.Open($Libro)
    $excel.CalculateFull()
    $wb.Worksheets.Item(1).Activate()
    $wb.RemovePersonalInformation = $true
    $wb.Save()
    $wb.ExportAsFixedFormat(0, $Pdf)
    $wb.Close($false)
}
finally {
    $excel.UseSystemSeparators = $separadores
    $excel.MapPaperSize = $mapa
    $excel.Quit()
    [void][Runtime.InteropServices.Marshal]::ReleaseComObject($excel)
}
