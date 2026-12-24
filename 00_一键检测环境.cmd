@echo off
chcp 65001 >nul
echo ==================================================
echo   KenFlow Open Edit v0.16 · 本机环境一键检测
echo   作者：司马涛肯 (KenFlow) · kenflow.ai-yundian.com
echo ==================================================
echo.
set MISSING=0

where python >nul 2>nul
if %errorlevel%==0 (
  for /f "delims=" %%i in ('python --version') do echo [OK] Python: %%i
) else (
  echo [缺失] 未检测到 Python 3！可直接交给豆包工作 / AI 助手照着 SKILL.md 自动安装
  set MISSING=1
)

where node >nul 2>nul
if %errorlevel%==0 (
  for /f "delims=" %%i in ('node -v') do echo [OK] Node.js: %%i
) else (
  echo [缺失] 未检测到 Node.js！可直接交给豆包工作 / AI 助手照着 SKILL.md 自动安装
  set MISSING=1
)

where ffmpeg >nul 2>nul
if %errorlevel%==0 (
  echo [OK] FFmpeg 已就绪
) else (
  echo [缺失] 未检测到 FFmpeg！可直接交给豆包工作运行 winget install Gyan.FFmpeg 自动安装
  set MISSING=1
)

python -c "import faster_whisper" >nul 2>nul
if %errorlevel%==0 (
  echo [OK] faster-whisper 本地听写引擎已就绪（口播词级时间戳/去口误）
) else (
  echo [可选-口播推荐] 未安装 faster-whisper（交给 AI 助手自动 pip install faster-whisper 即可）
)

where openfilm >nul 2>nul
if %errorlevel%==0 (
  echo [OK] OpenFilm CLI 已就绪（适合 3 分钟以上复杂多轨长片直出）
) else (
  echo [可选-长片推荐] 未检测到 OpenFilm（详见 references\04_OpenFilm与FFmpeg及Remotion引擎分工指南.md）
)

echo.
if %MISSING%==0 (
  echo 恭喜！核心引擎全部就绪：可直接把文件夹丢给豆包工作 / Codex / Claude Code 一句话全自动剪辑，或双击 01_一键出片.cmd 体验 10 秒出片！
) else (
  echo 提示：不用自己一个个找安装包！直接打开豆包电脑版切换「豆包工作」（或 Codex / Claude Code），
  echo 把本文件夹拖进去，发一句“照着 kenflow-open-edit/SKILL.md 帮我自动装齐缺的工具”即可！
)
pause
