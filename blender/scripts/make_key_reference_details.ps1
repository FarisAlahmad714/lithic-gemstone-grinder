$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

function Save-Detail([string]$source, [string]$destination, [int]$maxWidth) {
    $img = [System.Drawing.Image]::FromFile($source)
    $scale = $maxWidth / $img.Width
    $w = [int]($img.Width * $scale)
    $h = [int]($img.Height * $scale)
    $bmp = New-Object System.Drawing.Bitmap($w, $h)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.Clear([System.Drawing.Color]::FromArgb(12, 14, 18))
    $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.DrawImage($img, 0, 0, $w, $h)
    $codec = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
    $quality = New-Object System.Drawing.Imaging.EncoderParameter([System.Drawing.Imaging.Encoder]::Quality, 26L)
    $params = New-Object System.Drawing.Imaging.EncoderParameters(1)
    $params.Param[0] = $quality
    $bmp.Save($destination, $codec, $params)
    $params.Dispose()
    $quality.Dispose()
    $g.Dispose()
    $bmp.Dispose()
    $img.Dispose()
}

$root = 'C:\Users\Faris\.codex\generated_images\019f82e9-e641-7ad2-85b9-4af257ec1037'
Save-Detail "$root\exec-ea8810fa-1adc-47d5-9f54-cd2c50c6da09.png" 'C:\tmp\open_faces_thumb.jpg' 480
Save-Detail "$root\exec-c30b4420-cc1a-4058-8adc-7fa7077d84e3.png" 'C:\tmp\interaction_overlay_thumb.jpg' 480
Save-Detail "$root\exec-ca686ce2-04f0-4d78-8dc4-a8b7e8759046.png" 'C:\tmp\grinder_ref_1.jpg' 480

Get-Item -LiteralPath 'C:\tmp\open_faces_thumb.jpg','C:\tmp\interaction_overlay_thumb.jpg','C:\tmp\grinder_ref_1.jpg' | Select-Object Name, Length
