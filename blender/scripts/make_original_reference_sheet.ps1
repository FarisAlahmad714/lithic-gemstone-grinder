$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

$paths = @(
    'C:\Users\Faris\.codex\generated_images\019f82e9-e641-7ad2-85b9-4af257ec1037\exec-33ebb9f7-5551-4961-8c15-94d029a3afc3.png',
    'C:\Users\Faris\.codex\generated_images\019f82e9-e641-7ad2-85b9-4af257ec1037\exec-78b1a1e6-01c1-4c23-8ec6-a19ef7ea474c.png',
    'C:\Users\Faris\.codex\generated_images\019f82e9-e641-7ad2-85b9-4af257ec1037\exec-79b9e14a-2b5f-4022-ad19-e1d2d0128dd4.png',
    'C:\Users\Faris\.codex\generated_images\019f82e9-e641-7ad2-85b9-4af257ec1037\exec-c30b4420-cc1a-4058-8adc-7fa7077d84e3.png',
    'C:\Users\Faris\.codex\generated_images\019f82e9-e641-7ad2-85b9-4af257ec1037\exec-ca686ce2-04f0-4d78-8dc4-a8b7e8759046.png',
    'C:\Users\Faris\.codex\generated_images\019f82e9-e641-7ad2-85b9-4af257ec1037\exec-ea8810fa-1adc-47d5-9f54-cd2c50c6da09.png'
)

$canvas = New-Object System.Drawing.Bitmap(720, 480)
$g = [System.Drawing.Graphics]::FromImage($canvas)
$g.Clear([System.Drawing.Color]::FromArgb(12, 14, 18))
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$font = New-Object System.Drawing.Font('Arial', 14, [System.Drawing.FontStyle]::Bold)
$brush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)
$border = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(90, 100, 120), 2)

for ($i = 0; $i -lt $paths.Count; $i++) {
    $col = $i % 3
    $row = [Math]::Floor($i / 3)
    $x = $col * 240
    $y = $row * 240
    $img = [System.Drawing.Image]::FromFile($paths[$i])
    $maxW = 226
    $maxH = 202
    $scale = [Math]::Min($maxW / $img.Width, $maxH / $img.Height)
    $w = [int]($img.Width * $scale)
    $h = [int]($img.Height * $scale)
    $dx = $x + [int]((240 - $w) / 2)
    $dy = $y + 28 + [int](($maxH - $h) / 2)
    $g.DrawRectangle($border, $x + 5, $y + 5, 230, 230)
    $g.DrawString(('REF ' + ($i + 1)), $font, $brush, $x + 12, $y + 7)
    $g.DrawImage($img, $dx, $dy, $w, $h)
    $img.Dispose()
}

$codec = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
$quality = New-Object System.Drawing.Imaging.EncoderParameter([System.Drawing.Imaging.Encoder]::Quality, 22L)
$params = New-Object System.Drawing.Imaging.EncoderParameters(1)
$params.Param[0] = $quality
$canvas.Save('C:\tmp\open_faces_thumb.jpg', $codec, $params)

$params.Dispose()
$quality.Dispose()
$border.Dispose()
$brush.Dispose()
$font.Dispose()
$g.Dispose()
$canvas.Dispose()

Get-Item -LiteralPath 'C:\tmp\open_faces_thumb.jpg' | Select-Object Name, Length
