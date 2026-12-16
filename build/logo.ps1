# Dessine le logo (icône Windows, icône de page) à toutes les tailles.
param([string]$Preview='',[switch]$Ipad)
Add-Type -AssemblyName System.Drawing
function Pts($s,$k){ $l=@(); foreach($p in $s.Split(' ')){ $a=$p.Split(','); $l+=New-Object Drawing.PointF ([single]([double]$a[0]*$k)),([single]([double]$a[1]*$k)) }; ,[Drawing.PointF[]]$l }
$red=[Drawing.Color]::FromArgb(255,92,108); $blue=[Drawing.Color]::FromArgb(77,201,255); $ink=[Drawing.Color]::FromArgb(17,18,28); $white=[Drawing.Color]::FromArgb(248,246,240)
function Logo([int]$n){
  $b=New-Object Drawing.Bitmap $n,$n; $g=[Drawing.Graphics]::FromImage($b); $g.SmoothingMode='AntiAlias'; $g.PixelOffsetMode='HighQuality'; $k=$n/256.0
  $hex=Pts '128,6 234,67 234,189 128,250 22,189 22,67' $k
  $g.FillPolygon((New-Object Drawing.SolidBrush $white),$hex)
  $in=Pts '128,17 224.5,72.5 224.5,183.5 128,239 31.5,183.5 31.5,72.5' $k
  $g.FillPolygon((New-Object Drawing.SolidBrush $ink),$in)
  $path=New-Object Drawing.Drawing2D.GraphicsPath; $path.AddPolygon($in); $g.SetClip($path)
  $g.FillPolygon((New-Object Drawing.SolidBrush $red),(Pts '56,74 98,74 98,186 56,186' $k))
  $g.FillPolygon((New-Object Drawing.SolidBrush $blue),(Pts '158,74 200,74 200,186 158,186' $k))
  $blade=Pts '52,56 104,74 204,200 152,182' $k
  $pen=New-Object Drawing.Pen $ink,([single](22*$k)); $pen.LineJoin='Miter'; $g.DrawPolygon($pen,$blade)
  $g.FillPolygon((New-Object Drawing.SolidBrush $white),$blade); $g.Dispose(); $b }
function Png($b){ $m=New-Object IO.MemoryStream; $b.Save($m,[Drawing.Imaging.ImageFormat]::Png); ,$m.ToArray() }
if($Preview){ $s=New-Object Drawing.Bitmap 620,290; $g=[Drawing.Graphics]::FromImage($s); $g.Clear([Drawing.Color]::FromArgb(32,32,36)); $g.FillRectangle([Drawing.Brushes]::White,420,0,200,290)
  $g.DrawImage((Logo 256),10,15); $y=15; foreach($n in 96,48,32,24,16){ $g.DrawImage((Logo $n),290,$y,$n,$n); $g.DrawImage((Logo $n),450,$y,$n,$n); $y+=$n+12 }; $s.Save($Preview); exit }
# Icônes de la version iPad : fond plein, car iPadOS remplit la transparence en noir et arrondit lui-même les coins.
if($Ipad){ New-Item -ItemType Directory -Force docs\ipad | Out-Null
  foreach($n in 180,192,512){ $s=New-Object Drawing.Bitmap $n,$n,([Drawing.Imaging.PixelFormat]::Format24bppRgb); $g=[Drawing.Graphics]::FromImage($s); $g.Clear([Drawing.Color]::FromArgb(28,29,48)); $m=[int]($n*.74); $o=[int](($n-$m)/2); $g.DrawImage((Logo $m),$o,$o,$m,$m); $g.Dispose(); $s.Save((Join-Path $PWD "docs\ipad\icone-$n.png"),[Drawing.Imaging.ImageFormat]::Png) }; exit }
$sizes=16,20,24,32,40,48,64,128,256; $data=@(); foreach($n in $sizes){ $data+=,(Png (Logo $n)) }
$f=[IO.File]::Create((Join-Path $PWD 'build\app.ico')); $w=New-Object IO.BinaryWriter $f
$w.Write([uint16]0); $w.Write([uint16]1); $w.Write([uint16]$sizes.Count); $o=6+16*$sizes.Count
for($i=0;$i -lt $sizes.Count;$i++){ $d=[byte]($sizes[$i]%256); $w.Write($d); $w.Write($d); $w.Write([byte]0); $w.Write([byte]0); $w.Write([uint16]1); $w.Write([uint16]32); $w.Write([uint32]$data[$i].Length); $w.Write([uint32]$o); $o+=$data[$i].Length }
foreach($d in $data){ $w.Write([byte[]]$d) }; $w.Close()
[IO.File]::WriteAllText((Join-Path $PWD 'build\icon.txt'),'<link rel="icon" href="data:image/png;base64,'+[Convert]::ToBase64String((Png (Logo 64)))+'">')
