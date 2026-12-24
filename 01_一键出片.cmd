@echo off
chcp 65001 >nul
setlocal
set PLAN=%~1
if "%PLAN%"=="" set PLAN=%~dp0kenflow-open-edit\examples\demo_plan.json

echo ==================================================
echo   KenFlow 开源全自动剪辑 · 一键跑通 5 步出片
echo   当前分镜: %PLAN%
echo ==================================================
echo.
echo [1/4] 分镜硬闸门校验...
python "%~dp0kenflow-open-edit\scripts\kenflow_plan_check.py" --plan "%PLAN%"
if %errorlevel% neq 0 (
  echo 分镜未通过校验，请按上方提示修正后再运行。
  pause
  exit /b 1
)

echo.
echo [2/4] 批量渲染高清镜头...
node "%~dp0kenflow-open-edit\scripts\kenflow_render.mjs" --plan "%PLAN%" --out "%~dp0output\clips"
if %errorlevel% neq 0 (
  echo 渲染失败，请先双击 00_一键检测环境.cmd 检查 Node 和 FFmpeg。
  pause
  exit /b 1
)

echo.
echo [3/4] FFmpeg 自动拼片与音画合成...
python "%~dp0kenflow-open-edit\scripts\kenflow_assemble.py" --plan "%PLAN%" --clips "%~dp0output\clips" --out "%~dp0output\final_video.mp4"
if %errorlevel% neq 0 (
  pause
  exit /b 1
)

echo.
echo [4/4] 成片防死停抽帧自检...
python "%~dp0kenflow-open-edit\scripts\kenflow_motion_check.py" --video "%~dp0output\final_video.mp4" --out "%~dp0output\audit"

echo.
echo ==================================================
echo   全部跑通！成片已输出至: %~dp0output\final_video.mp4
echo   3x3 审看拼图位于: %~dp0output\audit\contact_sheet.jpg
echo ==================================================
pause
