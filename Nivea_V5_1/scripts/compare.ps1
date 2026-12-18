param([Parameter(Mandatory=$true)][string]$Before)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$render = Join-Path (Split-Path $PSScriptRoot) 'renders'
$width = 1460
$panel = 688
$gap = 20
$start = 32
$font = [Drawing.Font]::new('Segoe UI',21,[Drawing.FontStyle]::Bold)
$body = [Drawing.Font]::new('Segoe UI',13,[Drawing.FontStyle]::Regular)
$ink = [Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(59,44,81))
$soft = [Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(97,82,117))

function Write-Comparison {
    param([string]$File, [object[]]$Rows)
    $pixels = 95 + $Rows.Count * 585
    $bitmap = [Drawing.Bitmap]::new($width,$pixels)
    $canvas = [Drawing.Graphics]::FromImage($bitmap)
    try {
        $canvas.Clear([Drawing.Color]::FromArgb(244,242,248))
        $canvas.InterpolationMode = [Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
        $canvas.TextRenderingHint = [Drawing.Text.TextRenderingHint]::AntiAliasGridFit
        $canvas.DrawString('V5.0', $font, $ink, $start, 23)
        $canvas.DrawString('V5.1', $font, $ink, ($start+$panel+$gap), 23)
        for ($i = 0; $i -lt $Rows.Count; $i++) {
            $row = $Rows[$i]
            $y = 76 + 585*$i
            $canvas.DrawString($row[1], $body, $soft, $start, $y)
            for ($j = 0; $j -lt 2; $j++) {
                $folder = @($Before,$render)[$j]
                $source = Join-Path $folder ($row[0]+'.png')
                $photo = [Drawing.Image]::FromFile((Resolve-Path -LiteralPath $source).Path)
                try {
                    $x = $start + $j*($panel+$gap)
                    $crop = $row[2]
                    $src = [Drawing.RectangleF]::new($photo.Width*$crop[0],$photo.Height*$crop[1],
                        $photo.Width*$crop[2],$photo.Height*$crop[3])
                    $factor = [Math]::Min($panel/$src.Width, 535/$src.Height)
                    $target = [Drawing.RectangleF]::new($x+($panel-$src.Width*$factor)/2,$y+34,
                        $src.Width*$factor,$src.Height*$factor)
                    $canvas.DrawImage($photo,$target,$src,[Drawing.GraphicsUnit]::Pixel)
                } finally {
                    $photo.Dispose()
                }
            }
        }
        $bitmap.Save((Join-Path $render $File),[Drawing.Imaging.ImageFormat]::Png)
    } finally {
        $canvas.Dispose()
        $bitmap.Dispose()
    }
}

try {



    Write-Comparison 'sleeve_comparison.png' @(
       @('right','01    /    Shoulder',@(.18,.159,.678,.586)),
       @('raised','361    /    Reach',@(.004,.093,.737,.71)),
       @('heart','266    /    Elbow',@(.097,.236,.73,.675)),
       @('turn','465    /    Glance',@(.195,.201,.779,.792)),
       @('fall','266    /    Wrist',@(.019,.005,.731,.554))
    )
    Write-Comparison 'eye_comparison.png' @(
       @('head','01    /    Portrait',@(.15,.246,.72,.53)),
       @('eyes','01    /    Resting eyelids',@(.176,.011,.309,.505))
    )
} finally {
    $font.Dispose()
    $body.Dispose()
    $ink.Dispose()
    $soft.Dispose()
}


