# Arrange three unaltered Cycles frames for a quick preview.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$dir=Join-Path (Split-Path $PSScriptRoot -Parent) 'renders'
$files='0032','0266','0090'
$canvas=[Drawing.Bitmap]::new(1464,640)
$g=[Drawing.Graphics]::FromImage($canvas)
try {
    $g.Clear([Drawing.Color]::FromArgb(246,244,251))
    $g.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.PixelOffsetMode=[Drawing.Drawing2D.PixelOffsetMode]::HighQuality
    for($i=0;$i -lt 3;$i++){
        $image=[Drawing.Image]::FromFile((Join-Path $dir ('nivea_'+$files[$i]+'.png')))
        try{
            $g.DrawImage($image, [Drawing.Rectangle]::new(492*$i,0,480,640),0,0,$image.Width,$image.Height,[Drawing.GraphicsUnit]::Pixel)
        } finally { $image.Dispose() }
    }
    $canvas.Save((Join-Path $dir 'Nivea_5.0.png'),[Drawing.Imaging.ImageFormat]::Png)
} finally { $g.Dispose();$canvas.Dispose() }
