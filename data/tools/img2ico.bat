@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

:: 自动获取当前脚本目录里的 ffmpeg（和你的mkv2mp4脚本路径一致）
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
set /p folder=请输入包含 JPG/PNG 文件的文件夹路径：

:: 检查路径是否存在
if not exist "%folder%" (
    echo 路径不存在，请重新输入。
    goto INPUT
)

:: 去除路径末尾的反斜杠（避免拼接路径出错）
if "%folder:~-1%"=="\" set "folder=%folder:~0,-1%"

echo.
echo 开始批量转换 JPG/PNG → ICO ...
echo ======================================

:: 先处理 PNG 文件（修复核心：用单行长命令，避免换行符解析错误）
for %%f in ("%folder%\*.png") do (
    set "output=%%~dpnf.ico"
    
    if not exist "!output!" (
        echo.
        echo 正在转换：%%~nxf

        :: 简化版 FFmpeg 命令（单尺寸，兼容所有 FFmpeg 版本）
        "%ffmpeg_path%" -i "%%f" -s 256x256 -c:v png -pix_fmt rgba -y "!output!"

        :: 检查转换是否成功
        if !errorlevel! equ 0 (
            echo ✅ 成功：%%~nf.ico
        ) else (
            echo ❌ 失败：%%~nxf
        )

        echo --------------------------------------
    ) else (
        echo 已存在：%%~nf.ico ，跳过
    )
)

:: 再处理 JPG 文件
for %%f in ("%folder%\*.jpg") do (
    set "output=%%~dpnf.ico"
    
    if not exist "!output!" (
        echo.
        echo 正在转换：%%~nxf

        "%ffmpeg_path%" -i "%%f" -s 256x256 -c:v png -pix_fmt rgba -y "!output!"

        if !errorlevel! equ 0 (
            echo ✅ 成功：%%~nf.ico
        ) else (
            echo ❌ 失败：%%~nxf
        )

        echo --------------------------------------
    ) else (
        echo 已存在：%%~nf.ico ，跳过
    )
)

echo.
echo 全部任务完成！
pause