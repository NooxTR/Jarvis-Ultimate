@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo === J.A.R.V.I.S KURULUM / SETUP ===
echo Bu betik size sormadan bir sey indirmez. / This script downloads nothing without asking.
echo.
python --version >nul 2>&1
if not errorlevel 1 goto python_var
echo Python bulunamadi / Python not found.
echo   Elle: https://www.python.org/downloads/  ^(Add python.exe to PATH kutusunu isaretleyin^)
where winget >nul 2>&1
if errorlevel 1 goto python_yok
set /p WG="winget ile Python 3.12 simdi kurulsun mu? / Install Python 3.12 via winget now? [E/H]: "
if /i not "%WG%"=="E" goto python_yok
winget install -e --id Python.Python.3.12
if errorlevel 1 goto python_yok
echo.
echo Python kuruldu. Bu pencereyi kapatip KURULUM.bat'i yeniden calistirin. / Python installed: close this window and run KURULUM.bat again.
pause
exit /b 0
:python_yok
echo.
echo Python kurulmadi; kurulum tamamlanamadi. / Python was not installed; setup could not finish.
pause
exit /b 1
:python_var
python kurulum.py %*
if not exist "%USERPROFILE%\.jarvis" mkdir "%USERPROFILE%\.jarvis"
if exist gemini_key.txt (
  if not exist "%USERPROFILE%\.jarvis\gemini_key.txt" copy gemini_key.txt "%USERPROFILE%\.jarvis\gemini_key.txt" >nul
  del gemini_key.txt
)
python jarvis.py --kontrol
echo.
echo Simdi BASLAT.bat dosyasina cift tiklayin. / Now double-click BASLAT.bat.
pause
