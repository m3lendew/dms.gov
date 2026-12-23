@echo off
rem Renders every photograph with the graphics card, then rebuilds the site. Safe to stop and start again.
setlocal
cd /d "%~dp0..\.."
set "B="
for /f "delims=" %%D in ('dir /b /ad /o-n "%ProgramFiles%\Blender Foundation\Blender *" 2^>nul') do if not defined B set "B=%ProgramFiles%\Blender Foundation\%%D\blender.exe"
if not defined B for /f "delims=" %%F in ('where blender 2^>nul') do if not defined B set "B=%%F"
if not defined B if exist "F:\F Drive apps\blender.exe" set "B=F:\F Drive apps\blender.exe"
if not defined B echo Blender was not found. Install it from blender.org and run this again.& pause & exit /b 1
echo Using "%B%"
"%B%" -b --factory-startup -P "tools\darkroom\scenes.py" -- --scale 1 --samples 512 %*
if errorlevel 1 echo Some photographs failed. Run this again to retry them.& pause & exit /b 1
call npm run build
pause
