param([string]$Out='Nexlocke.exe',[string]$Src='build\App.cs',[string]$Setup='build\Setup.cs',[string]$Site='https://github.com/DevNiran/nexlocke/releases/latest/download/')
# Chaque compilation a une version plus haute : c'est ce que l'app compare pour se mettre à jour.
$d=Get-Date; $v='{0}.{1}.{2}.{3}' -f $d.Year,($d.Month*100+$d.Day),($d.Hour*100+$d.Minute),$d.Second
[IO.File]::WriteAllText((Join-Path $PWD 'build\Version.cs'),"[assembly: System.Reflection.AssemblyVersion(`"$v`")] static class Build { public const string Site = `"$Site`"; }")
$fw="$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319"; $l='build\lib'
$dll='Microsoft.Web.WebView2.Core.dll','Microsoft.Web.WebView2.WinForms.dll','WebView2Loader.dll'
& "$fw\csc.exe" /nologo /target:winexe /platform:x64 /optimize /codepage:65001 /win32icon:build\app.ico /resource:nuzlocke-lol.html,index.html ($dll | ForEach-Object { "/resource:$l\$_,$_" }) "/r:$l\$($dll[0])" "/r:$l\$($dll[1])" /r:System.Windows.Forms.dll /r:System.Drawing.dll /r:System.Web.Extensions.dll "/out:$Out" $Src build\Lcu.cs build\Tft.cs build\Vault.cs build\Online.cs build\Version.cs $Setup
exit $LASTEXITCODE
