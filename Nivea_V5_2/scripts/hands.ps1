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

$bitmap=[Drawing.Bitmap]::new(1472,1118)
$canvas=[Drawing.Graphics]::FromImage($bitmap)
try {
    $canvas.Clear([Drawing.Color]::FromArgb(244,242,248))
    $canvas.InterpolationMode = [Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $canvas.TextRenderingHint = [Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    $names='relax','half','grip'
    $labels='Relax   1.0','Grip   0.5','Grip   1.0'
    $sides='L','R'
    for($i=0;$i -lt 3;$i++){
        $x=26+478*$i
        $canvas.DrawString($labels[$i],$font,$ink,$x,18)
        for($j=0;$j -lt 2;$j++){
            $y=66+520*$j
            $canvas.DrawString('Hand.'+$sides[$j],$body,$soft,$x,$y)
            $photo=[Drawing.Image]::FromFile((Resolve-Path (Join-Path $render ($names[$i]+'_'+$sides[$j]+'.png'))).Path)
            try {$canvas.DrawImage($photo,$x,($y+32),464,464)}finally{$photo.Dispose()}
        }
    }
    $bitmap.Save((Join-Path $render 'hands.png'),[Drawing.Imaging.ImageFormat]::Png)
} finally {
    $canvas.Dispose()
    $bitmap.Dispose()
    $font.Dispose()
    $body.Dispose()
    $ink.Dispose()
    $soft.Dispose()
}
