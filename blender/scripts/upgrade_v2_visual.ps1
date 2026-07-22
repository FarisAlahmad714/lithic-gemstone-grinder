$ErrorActionPreference = 'Stop'
$source = 'C:\Users\Faris\gemstone-grinder-blender\build_grinder_v3_reference_matched.py'
$runner = 'C:\Users\Faris\gemstone-grinder-blender\build_grinder_v2.py'
$text = [System.IO.File]::ReadAllText($source).Replace("`r`n", "`n")
$old = 'exec(compile(base_source.split(marker, 1)[0], BASE_SCRIPT, "exec"), globals(), globals())' + "`n`n" + 'scene["revision"]'
$new = 'exec(compile(base_source.split(marker, 1)[0], BASE_SCRIPT, "exec"), globals(), globals())' + "`n`n" + '# The imported base declares its own output folder; restore this revision output.' + "`n" + 'OUT = os.path.join(ROOT, "renders_v5")' + "`n" + 'os.makedirs(OUT, exist_ok=True)' + "`n`n" + 'scene["revision"]'
if (-not $text.Contains($old)) { throw 'V5 output reset insertion point not found' }
$text = $text.Replace($old, $new)
[System.IO.File]::WriteAllText($source, $text, [System.Text.UTF8Encoding]::new($false))
[System.IO.File]::Copy($source, $runner, $true)
Write-Output 'V5 output directory persistence fixed.'
