@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

:: 获取当前脚本所在目录里的 ffmpeg
set "ffmpeg_path=%~dp0ffmpeg-8.0.1-full_build\bin\ffmpeg.exe"

:: 检查 ffmpeg 是否存在
if not exist "%ffmpeg_path%" (
    echo 未找到 ffmpeg.exe
    echo 期望路径：
    echo %ffmpeg_path%
    pause
    exit /b
)

echo ✅ 检测到 ffmpeg
echo.

:INPUT
set /p folder=请输入包含 SRT 文件的文件夹路径：

if not exist "%folder%" (
    echo 路径不存在，请重新输入。
    goto INPUT
)

echo.
echo 开始批量 SRT → VTT 转换...
echo ======================================

for %%f in ("%folder%\*.srt") do (
    if not exist "%%~dpnf.vtt" (
        echo 正在转换：%%~nxf

        "%ffmpeg_path%" -i "%%f" "%%~dpnf.vtt"

        if !errorlevel! equ 0 (
            echo ✅ 成功：%%~nf.vtt
        ) else (
            echo ❌ 失败：%%~nxf
        )

        echo --------------------------------------
    ) else (
        echo 已存在：%%~nf.vtt ，跳过
    )
)

echo.
echo 全部转换完成！
pause