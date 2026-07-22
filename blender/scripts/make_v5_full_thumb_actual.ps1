$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$source = 'C:\Users\Faris\gemstone-grinder-blender\renders_v2\v5_depth_matched_display.png'
$destination = 'C:\tmp\open_faces_thumb.jpg'
$img = [System.Drawing.Image]::FromFile($source)
$width = 640
$height = [int]($img.Height * ($width / $img.Width))
$bmp = New-Object System.Drawing.Bitmap($width, $height)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$g.DrawImage($img, 0, 0, $width, $height)
$codec = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
$quality = New-Object System.Drawing.Imaging.EncoderParameter([System.Drawing.Imaging.Encoder]::Quality, 55L)
$params = New-Object System.Drawing.Imaging.EncoderParameters(1)
$params.Param[0] = $quality
$bmp.Save($destination, $codec, $params)
$params.Dispose(); $quality.Dispose(); $g.Dispose(); $bmp.Dispose(); $img.Dispose()
Get-Item -LiteralPath $destination | Select-Object Name, Length
