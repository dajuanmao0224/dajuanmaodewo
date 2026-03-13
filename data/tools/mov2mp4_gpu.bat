@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

:: 获取当前脚本所在目录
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

:: 检测 NVENC
echo 正在检测 NVIDIA NVENC 编码器...
"%ffmpeg_path%" -hide_banner -encoders | findstr /i "h264_nvenc" >nul

if errorlevel 1 (
    echo.
    echo ❌ 未检测到 h264_nvenc 编码器！
    echo 请确认：
    echo 1. 使用支持 NVENC 的 ffmpeg
    echo 2. 已安装 NVIDIA 显卡驱动
    pause
    exit /b
)

echo ✅ 检测到 NVENC
echo.

:INPUT
set /p folder=请输入包含 mov 文件的文件夹路径： 

if not exist "%folder%" (
    echo 路径不存在，请重新输入。
    goto INPUT
)

echo.
echo 开始批量转换 MOV → MP4 （GPU NVENC 高质量模式）
echo ======================================

for %%f in ("%folder%\*.mov") do (
    if not exist "%%~dpnf.mp4" (
        echo 正在转换：%%~nxf

        "%ffmpeg_path%" -hwaccel cuda -i "%%f" ^
        -c:v h264_nvenc ^
        -preset p7 ^
        -cq 18 ^
        -b:v 0 ^
        -profile:v high ^
        -pix_fmt yuv420p ^
        -c:a copy ^
        "%%~dpnf.mp4"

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
echo 全部完成！
pause