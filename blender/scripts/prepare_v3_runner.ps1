$ErrorActionPreference = 'Stop'
$path = 'C:\Users\Faris\gemstone-grinder-blender\build_grinder_v3_reference_matched.py'
$text = [System.IO.File]::ReadAllText($path)
$old = 'BASE_SCRIPT = os.path.join(ROOT, "build_grinder_v2.py")'
$new = 'BASE_SCRIPT = os.path.join(ROOT, "build_grinder_v2_base_snapshot.py")'
if (-not $text.Contains($old)) { throw 'V3 base-script line not found.' }
$text = $text.Replace($old, $new)
[System.IO.File]::WriteAllText($path, $text, [System.Text.UTF8Encoding]::new($false))
Write-Output 'Prepared V3 to use the preserved V2 mechanical base.'
