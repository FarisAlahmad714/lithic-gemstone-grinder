$ErrorActionPreference = 'Stop'
$path = 'C:\Users\Faris\gemstone-grinder-blender\build_grinder_v2.py'
$text = [System.IO.File]::ReadAllText($path)
$old = '    data.energy = energy'
$new = @'
    # Geometry is authored numerically in millimetres, so Cycles sees a scene
    # roughly 1000x larger than a conventional metre-scale product setup.
    data.energy = energy * 900.0
'@
if (-not $text.Contains($old)) { throw 'Lighting source line not found.' }
$text = $text.Replace($old, $new.TrimEnd())
[System.IO.File]::WriteAllText($path, $text, [System.Text.UTF8Encoding]::new($false))
Write-Output 'Applied Cycles millimetre-scale lighting correction.'
