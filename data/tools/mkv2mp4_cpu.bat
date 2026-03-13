@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

:: 自动获取当前脚本目录里的 ffmpeg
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
set /p folder=请输入包含 MKV 文件的文件夹路径：

if not exist "%folder%" (
    echo 路径不存在，请重新输入。
    goto INPUT
)

echo.
echo 开始批量 CPU 转换 MKV → MP4 ...
echo ======================================

for %%f in ("%folder%\*.mkv") do (
    if not exist "%%~dpnf.mp4" (
        echo.
        echo 正在转换：%%~nxf

        "%ffmpeg_path%" -i "%%f" ^
        -c:v libx264 ^
        -preset slow ^
        -crf 18 ^
        -c:a aac -b:a 192k "%%~dpnf.mp4"

        if !errorlevel! equ 0 (
            echo ✅ 成功：%%~nf.mp4
        ) else (
            echo ❌ 失败：%%~nxf
        )

        echo --------------------------------------
    ) else (
        echo 已存在：%%~nf.mp4 ，跳过
    )
)

echo.
echo 全部任务完成！
pause