import psutil
import time
import csv
from datetime import datetime, timezone

def find_server_process(exe_name="test1.exe"):
    """遍历所有进程，寻找指定名字且带有 '-server' 参数的进程"""
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            name = proc.info.get('name')
            cmdline = proc.info.get('cmdline')
            
            # 匹配 exe 名字并且确保命令行参数存在
            if name and name.lower() == exe_name.lower() and cmdline:
                # 将所有参数转为小写对比，防止大小写问题
                args = [str(arg).lower() for arg in cmdline]
                if '-server' in args:
                    return proc
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return None

if __name__ == '__main__':
    # ==================================================
    # 请在这里填入你的游戏执行文件名称（带 .exe）
    EXE_NAME = "UnrealGame.exe"  
    # ==================================================
    local_time = time.localtime()
    CSV_FILENAME = "PerformanceLog_"+time.strftime("%Y_%m_%d_%H_%M_%S", local_time)+".csv"

    print("=========================================")
    print(f"正在寻找包含 '-server' 参数的 {EXE_NAME} 服务端进程...")
    
    target_process = find_server_process(EXE_NAME)

    if not target_process:
        print("错误：未找到 Server 进程！请确保你已经先运行了带 -server 参数的服务端。")
        input("按回车键退出...")
        exit()

    print(f"成功锁定 Server 进程！(PID: {target_process.pid})")
    
    # 设定 2026年1月1日 00:00:00 UTC 的基准时间
    epoch_2026 = datetime(2026, 1, 1, tzinfo=timezone.utc).timestamp()

    # 打开 CSV 文件准备写入
    with open(CSV_FILENAME, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        # 写入表头
        writer.writerow(['AbsoluteTime_ms', 'CPU_Percent', 'Memory_MB'])
        
        print(f"开始记录性能数据到 {CSV_FILENAME}")
        print("（按 Ctrl+C 可以随时停止记录）")
        print("-----------------------------------------")
        
        try:
            # 第一次调用 cpu_percent 只是为了初始化基准，通常返回 0.0，不记录
            target_process.cpu_percent(interval=None)
            
            while True:
                # interval=1.0 表示脚本会在这里停顿 1 秒，并计算这 1 秒内的平均 CPU 使用率
                cpu_usage = target_process.cpu_percent(interval=1.0)
                
                # 获取实际使用的物理内存 (RSS - Resident Set Size)，并转换为 MB
                memory_mb = target_process.memory_info().rss / (1024 * 1024)
                
                # 获取当前实际时间的 Unix 时间戳
                current_timestamp = datetime.now(timezone.utc).timestamp()

                # 减去2026年的基准，并乘以1000转换为毫秒
                now_ms = int((current_timestamp - epoch_2026) * 1000)
                
                # 写入 CSV 文件
                writer.writerow([now_ms, round(cpu_usage, 2), round(memory_mb, 2)])
                file.flush()
                # 在控制台同步打印，方便观察
                print(f"时间: {now_ms} | CPU: {cpu_usage:.2f}% | 内存: {memory_mb:.2f} MB")
                
        except KeyboardInterrupt:
            print("\n监控已手动停止。")
        except psutil.NoSuchProcess:
            print("\nServer 进程已结束，监控自动停止。")
        
    input("数据已保存，按回车键退出...")