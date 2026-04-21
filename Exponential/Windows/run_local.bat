@echo off
echo ====================================================
echo    UE5 本地自动化压测脚本 (服务端 + 5个并发客户端)
echo ====================================================
:: 将工作目录强制拉回到当前脚本所在的目录
cd /d "%~dp0"
:: 1. 创建日志文件夹存放数据
echo 正在创建日志文件夹...
mkdir "%~dp0TestLocalLogs" 2>nul

:: 2. 启动本地无头服务器 (记得把 ThirdPersonMap 换成你的地图名)
echo [1/3] 正在启动本地服务器...
start "UE_Server" test1.exe Lvl_TopDown?listen -server -log -nullrhi -abslog="%~dp0TestLocalLogs\Server.log"  

:: 3. 等待服务器初始化 (非常关键！给服务器5秒钟时间开放端口)
echo 等待 5 秒让服务器完全启动并监听端口...
timeout /T 5 /NOBREAK

echo 正在开启性能监控...
start /B python MonitorServer.py

:: 4. 批量启动客户端，连入本地服务器 (IP 必须填 127.0.0.1)
echo [2/3] 正在启动 10 个并发客户端...
FOR /L %%i IN (1,1,10) DO (
    start "UE_Client_%%i" test1.exe 127.0.0.1 -nullrhi -NoSound -WINDOWED -log -abslog="%~dp0TestLocalLogs\Client_%%i.log" -ExecCmds="t.MaxFPS 30; t.MaxFPSBackground 30"
    :: 极其重要：每个客户端启动后，强制暂停 2 秒，把硬盘读写带宽让出来给上一个客户端加载地图
    timeout /T 2 /NOBREAK

)

:: 5. 压测倒计时
echo [3/3] 所有节点已就绪，压测进行中 (运行 120 秒)...
timeout /T 120 /NOBREAK

:: 6. 一键清理战场
echo 时间到，正在强制关闭所有服务端和客户端进程...
taskkill /F /IM UnrealGame.exe /T

taskkill /F /IM "python.exe" /T >nul 2>&1

echo.
echo 测试完美结束！请前往 TestLogs 文件夹提取 CSV/日志数据。
pause