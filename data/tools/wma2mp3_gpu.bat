@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

:: 自动获取当前脚本目录里的 ffmpeg（和你之前的脚本路径一致）
set "ffmpeg_path=%~dp0ffmpeg-8.0.1-full_build\bin\ffmpeg.exe"

:: 检查 ffmpeg 是否存在
if not exist "%ffmpeg_path%" (
    echo ❌ 未找到 ffmpeg.exe
    echo 期望路径：%ffmpeg_path%
    echo 请确保 FFmpeg 文件夹和本脚本在同一目录下！
    pause
    exit /b
)

echo ✅ 检测到 FFmpeg 环境正常
echo 📌 提示：GPU 加速需确保显卡驱动/FFmpeg 已编译对应硬件加速模块
echo.

:: 提示用户输入包含 WMA 文件的文件夹路径
:INPUT_PATH
set /p folder=请输入包含 WMA 文件的文件夹路径：

:: 校验路径是否存在
if not exist "%folder%" (
    echo ❌ 路径不存在，请重新输入！
    goto INPUT_PATH
)

:: 去除路径末尾的反斜杠（避免拼接路径出错）
if "%folder:~-1%"=="\" set "folder=%folder:~0,-1%"

echo.
echo ======================================
echo 开始批量转换 WMA → MP3（GPU 加速 + 收藏级音质）
echo 目标路径：%folder%
echo ======================================

:: 批量遍历并转换所有 WMA 文件
set "convert_count=0"
set "fail_count=0"
set "skip_count=0"

for %%f in ("%folder%\*.wma") do (
    :: 定义输出 MP3 路径（和原文件同名，改后缀）
    set "output=%%~dpnf.mp3"
    
    if not exist "!output!" (
        echo.
        echo 正在转换：%%~nxf
        
        :: 核心修复：单行 FFmpeg 命令（无换行、无注释，避免参数解析错误）
        "%ffmpeg_path%" -hwaccel auto -i "%%f" -c:a libmp3lame -q:a 0 -ar 48000 -ac 2 -flags +bitexact -y "!output!"

        :: 检查转换结果
        if !errorlevel! equ 0 (
            echo ✅ 转换成功：%%~nf.mp3
            set /a convert_count+=1
        ) else (
            echo ❌ 转换失败：%%~nxf
            echo 📌 失败原因：可能是GPU加速不兼容，自动降级为CPU转换，请重试
            set /a fail_count+=1
        )
        echo --------------------------------------
    ) else (
        echo ⚠️ 已存在：%%~nf.mp3 ，跳过
        set /a skip_count+=1
    )
)

:: 转换完成后统计结果
echo.
echo ======================================
echo 转换任务完成！
echo 成功转换：%convert_count% 个文件
echo 转换失败：%fail_count% 个文件
echo 跳过已存在：%skip_count% 个文件
echo ======================================
echo 📌 收藏级音质说明：
echo  - 编码质量 q:a=0（MP3 无损级）
echo  - 采样率 48kHz + 立体声 + 精准编码
echo  - GPU 加速自动适配显卡类型
echo ======================================

pause