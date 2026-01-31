"""
Guinevere Unified Launcher
Runs Web Server and Interrupt Monitor in a single window
"""

import subprocess
import sys
import time
import os
import signal
from pathlib import Path
import threading

def stream_output(process, prefix):
    """Stream subprocess output to main console with prefix"""
    for line in iter(process.stdout.readline, ''):
        if line:
            print(f"[{prefix}] {line.strip()}")

def main():
    print("================================================")
    print("   GUINEVERE UNIFIED LAUNCHER")
    print("================================================")
    
    # Check for arguments
    enable_interrupt = "--interrupt" in sys.argv
    
    processes = []
    
    try:
        # 1. Start Web Server
        print("Starting Web Server...")
        server_cmd = [sys.executable, "web_server.py"]
        # Use unbuffered output for real-time logging
        env = os.environ.copy()
        env["PYTHONUNBUFFERED"] = "1"
        
        server_proc = subprocess.Popen(
            server_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            env=env
        )
        processes.append(server_proc)
        
        # Start thread to read server output
        t_server = threading.Thread(target=stream_output, args=(server_proc, "SERVER"), daemon=True)
        t_server.start()
        
        # 2. Start Interrupt Monitor (if enabled)
        if enable_interrupt:
            print("Starting Interrupt Monitor...")
            monitor_cmd = [sys.executable, "interrupt_monitor.py"]
            monitor_proc = subprocess.Popen(
                monitor_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                env=env
            )
            processes.append(monitor_proc)
            
            # Start thread to read monitor output
            t_monitor = threading.Thread(target=stream_output, args=(monitor_proc, "VOICE"), daemon=True)
            t_monitor.start()
            
        print("================================================")
        print(" Guinevere is running! Press Ctrl+C to stop.")
        print("================================================")
        
        # Open Browser
        try:
            os.startfile("index.html")
        except:
            pass
            
        # Keep main thread alive
        while True:
            time.sleep(1)
            # Check if processes are still alive
            if server_proc.poll() is not None:
                print("Server exited unexpectedly.")
                break
                
    except KeyboardInterrupt:
        print("\nStopping Guinevere...")
    finally:
        print("Terminating processes...")
        for p in processes:
            if p.poll() is None:
                p.terminate()
                try:
                    p.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    p.kill()
        print("Goodbye!")

if __name__ == "__main__":
    main()
