# Compile Nexlocke et publie une nouvelle version sur GitHub. Les apps installées la reçoivent dans les 3 heures, ou au lancement.
param([Parameter(Mandatory)][string]$Notes)
$ErrorActionPreference='Stop'; Set-Location (Split-Path $PSScriptRoot)
python build\assemble.py; if($LASTEXITCODE){throw 'assemblage'}
New-Item -ItemType Directory -Force sortie | Out-Null
powershell.exe -NoProfile -ExecutionPolicy Bypass -File build\build.ps1 'sortie\Nexlocke.exe'; if($LASTEXITCODE){throw 'compilation'}
$v=[Reflection.AssemblyName]::GetAssemblyName("$PWD\sortie\Nexlocke.exe").Version
[IO.File]::WriteAllText("$PWD\sortie\version.txt","$v $((Get-FileHash sortie\Nexlocke.exe -Algorithm SHA256).Hash)")
git add -A; if(git status --porcelain){ git commit -m "Version $v : $Notes"; if($LASTEXITCODE){throw 'commit'} }
git push -u origin main; if($LASTEXITCODE){throw 'envoi'}
gh release create "v$v" sortie\Nexlocke.exe sortie\version.txt --title "Nexlocke $v" --notes $Notes; if($LASTEXITCODE){throw 'publication'}
