@echo off
echo ====================================================
echo    UE5 本地自动化压测脚本 (服务端 + 1个并发客户端)
echo ====================================================
:: 将工作目录强制拉回到当前脚本所在的目录
cd /d "%~dp0"
:: 1. 创建日志文件夹存放数据
echo 正在创建日志文件夹...
mkdir "%~dp0TestRemoteLogs" 2>nul

:: 4. 批量启动客户端，连入本地服务器 (IP 必须填 127.0.0.1)
echo [1/2] 正在启动 1 个并发客户端...
start "UE_Client_base" test1.exe 000.000.000.000 -nullrhi -NoSound -WINDOWED -log -abslog="%~dp0TestRemoteLogs\Client_injected.log"  -ExecCmds="t.MaxFPS 30; t.MaxFPSBackground 30"

:: 5. 压测倒计时
echo [2/2] 所有节点已就绪，压测进行中 (运行 120 秒)...
timeout /T 120 /NOBREAK

:: 6. 一键清理战场
echo 时间到，正在强制关闭所有服务端和客户端进程...
taskkill /F /IM UnrealGame.exe /T

echo.
echo 测试完美结束！请前往 TestLogs 文件夹提取 CSV/日志数据。
pause