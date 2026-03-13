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

echo 正在检测是否支持 NVIDIA NVENC 编码...
"%ffmpeg_path%" -hide_banner -encoders | findstr /i "h264_nvenc" >nul

if errorlevel 1 (
    echo.
    echo ❌ 未检测到 h264_nvenc 编码器！
    echo 请确认：
    echo 1. 你安装的是支持 NVENC 的 FFmpeg 版本
    echo 2. 已正确安装 NVIDIA 显卡驱动
    echo.
    pause
    exit /b
)

echo ✅ 检测通过，支持 NVIDIA NVENC 编码
echo.

:INPUT
set /p folder=请输入包含 RMVB 文件的文件夹路径：

if not exist "%folder%" (
    echo 路径不存在，请重新输入。
    goto INPUT
)

echo.
echo 开始批量 GPU 转换 RMVB → MP4 ...
echo ======================================

for %%f in ("%folder%\*.rmvb") do (
    echo.
    echo 正在转换：%%~nxf

    "%ffmpeg_path%" -i "%%f" ^
    -c:v h264_nvenc ^
    -preset p7 ^
    -tune hq ^
    -profile:v high ^
    -rc vbr_hq ^
    -cq 16 ^
    -b:v 0 ^
    -look_ahead 1 ^
    -spatial_aq 1 ^
    -temporal_aq 1 ^
    -bf 4 ^
    -c:a aac -b:a 256k "%%~dpnf.mp4"

    if !errorlevel! equ 0 (
        echo ✅ 成功：%%~nf.mp4
    ) else (
        echo ❌ 失败：%%~nxf
    )
)

echo.
echo 全部任务完成！
pause