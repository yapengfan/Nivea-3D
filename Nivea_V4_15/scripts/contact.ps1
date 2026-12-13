$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$dest=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../renders')).Path
$sheet=[System.Drawing.Bitmap]::new(1328,1078)
$g=[System.Drawing.Graphics]::FromImage($sheet)
$g.Clear([System.Drawing.Color]::FromArgb(247,245,249))
$g.InterpolationMode='HighQualityBicubic'
$g.TextRenderingHint='AntiAliasGridFit'
$font=[System.Drawing.Font]::new('Segoe UI',16,[System.Drawing.FontStyle]::Bold)
$ink=[System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(78,56,112))
function Add-Panel ($Path,$X,$Y,$Height,$SourceX,$SourceY,$SourceWidth,$SourceHeight){
    $img=[System.Drawing.Image]::FromFile((Resolve-Path -LiteralPath $Path).Path)
    $g.DrawImage($img,[System.Drawing.Rectangle]::new($X,$Y,640,$Height),$SourceX,$SourceY,$SourceWidth,$SourceHeight,[System.Drawing.GraphicsUnit]::Pixel)
    $img.Dispose()
}
$g.DrawString('V4.14     /     Reunion',$font,$ink,16,14)
$g.DrawString('V4.15     /     Perle',$font,$ink,672,14)
Add-Panel (Join-Path $dest '../../Nivea_V4_14/renders/front.png') 16 58 544 106 130 1000 850
Add-Panel (Join-Path $dest 'front.png') 672 58 544 106 130 1000 850
Add-Panel (Join-Path $dest 'prior_backdetail.png') 16 618 444 0 52 680 472
Add-Panel (Join-Path $dest 'backdetail.png') 672 618 444 0 62 810 562
$sheet.Save((Join-Path $dest 'comparison.png'),[System.Drawing.Imaging.ImageFormat]::Png)
foreach($x in @($g,$sheet,$font,$ink)){$x.Dispose()}
