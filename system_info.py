#!/usr/bin/env python3
"""
System Information Tool for Debugging
Prints comprehensive system information for debugging purposes.
"""

import os
import sys
import platform
import socket
import subprocess
import time
from datetime import datetime

def run_command(command):
    """Run a shell command and return the output."""
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=10)
        return result.stdout.strip() if result.returncode == 0 else f"Error: {result.stderr.strip()}"
    except Exception as e:
        return f"Error: {str(e)}"

def get_cpu_info():
    """Get CPU information."""
    try:
        with open('/proc/cpuinfo', 'r') as f:
            cpuinfo = f.read()

        # Extract basic CPU info
        model = ""
        cores = 0
        for line in cpuinfo.split('\n'):
            if line.startswith('model name'):
                model = line.split(':')[1].strip()
            elif line.startswith('processor'):
                cores += 1

        return {
            'model': model,
            'cores': cores,
            'architecture': platform.machine()
        }
    except Exception as e:
        return {'error': str(e)}

def get_memory_info():
    """Get memory information."""
    try:
        with open('/proc/meminfo', 'r') as f:
            meminfo = f.read()

        mem_total = 0
        mem_available = 0
        for line in meminfo.split('\n'):
            if line.startswith('MemTotal:'):
                mem_total = int(line.split()[1]) // 1024  # Convert to MB
            elif line.startswith('MemAvailable:'):
                mem_available = int(line.split()[1]) // 1024  # Convert to MB

        return {
            'total_mb': mem_total,
            'available_mb': mem_available,
            'used_mb': mem_total - mem_available,
            'usage_percent': round((mem_total - mem_available) / mem_total * 100, 1) if mem_total > 0 else 0
        }
    except Exception as e:
        return {'error': str(e)}

def get_disk_info():
    """Get disk usage information."""
    try:
        result = subprocess.run(['df', '-h', '/'], capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            if len(lines) >= 2:
                # Skip header, get root filesystem info
                parts = lines[1].split()
                return {
                    'filesystem': parts[0],
                    'size': parts[1],
                    'used': parts[2],
                    'available': parts[3],
                    'use_percent': parts[4]
                }
        return {'error': 'Could not get disk information'}
    except Exception as e:
        return {'error': str(e)}

def get_network_info():
    """Get network interface information."""
    try:
        interfaces = {}
        result = subprocess.run(['ip', 'addr', 'show'], capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            current_interface = None
            for line in result.stdout.split('\n'):
                line = line.strip()
                if line and not line.startswith(' '):
                    # New interface
                    parts = line.split(':')
                    if len(parts) >= 2:
                        current_interface = parts[1].strip()
                        interfaces[current_interface] = {'addresses': []}
                elif line.startswith('    inet ') and current_interface:
                    # IP address
                    addr = line.split()[1].split('/')[0]
                    interfaces[current_interface]['addresses'].append(addr)

        # Get hostname
        hostname = socket.gethostname()
        try:
            ip_address = socket.gethostbyname(hostname)
        except:
            ip_address = "N/A"

        return {
            'hostname': hostname,
            'primary_ip': ip_address,
            'interfaces': interfaces
        }
    except Exception as e:
        return {'error': str(e)}

def main():
    """Main function to print system information."""
    print("=" * 60)
    print("SYSTEM INFORMATION FOR DEBUGGING")
    print("=" * 60)
    print(f"Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S %Z')}")
    print(f"Python version: {sys.version}")
    print()

    # Operating System Information
    print("OPERATING SYSTEM:")
    print("-" * 30)
    print(f"System: {platform.system()}")
    print(f"Release: {platform.release()}")
    print(f"Version: {platform.version()}")
    print(f"Machine: {platform.machine()}")
    print(f"Processor: {platform.processor()}")

    # Distribution info (Linux specific)
    if platform.system() == "Linux":
        dist_info = run_command("lsb_release -a 2>/dev/null || cat /etc/os-release 2>/dev/null || echo 'Distribution info not available'")
        print(f"Distribution: {dist_info}")

    print()

    # CPU Information
    print("CPU INFORMATION:")
    print("-" * 30)
    cpu_info = get_cpu_info()
    if 'error' not in cpu_info:
        print(f"Model: {cpu_info['model']}")
        print(f"Cores: {cpu_info['cores']}")
        print(f"Architecture: {cpu_info['architecture']}")
    else:
        print(f"Error getting CPU info: {cpu_info['error']}")

    print()

    # Memory Information
    print("MEMORY INFORMATION:")
    print("-" * 30)
    mem_info = get_memory_info()
    if 'error' not in mem_info:
        print(f"Total: {mem_info['total_mb']} MB")
        print(f"Used: {mem_info['used_mb']} MB")
        print(f"Available: {mem_info['available_mb']} MB")
        print(f"Usage: {mem_info['usage_percent']}%")
    else:
        print(f"Error getting memory info: {mem_info['error']}")

    print()

    # Disk Information
    print("DISK INFORMATION:")
    print("-" * 30)
    disk_info = get_disk_info()
    if 'error' not in disk_info:
        print(f"Filesystem: {disk_info['filesystem']}")
        print(f"Size: {disk_info['size']}")
        print(f"Used: {disk_info['used']} ({disk_info['use_percent']})")
        print(f"Available: {disk_info['available']}")
    else:
        print(f"Error getting disk info: {disk_info['error']}")

    print()

    # Network Information
    print("NETWORK INFORMATION:")
    print("-" * 30)
    net_info = get_network_info()
    if 'error' not in net_info:
        print(f"Hostname: {net_info['hostname']}")
        print(f"Primary IP: {net_info['primary_ip']}")
        print("Network Interfaces:")
        for interface, info in net_info['interfaces'].items():
            if info['addresses']:
                print(f"  {interface}: {', '.join(info['addresses'])}")
            else:
                print(f"  {interface}: No IP address")
    else:
        print(f"Error getting network info: {net_info['error']}")

    print()

    # System Load and Uptime
    print("SYSTEM LOAD & UPTIME:")
    print("-" * 30)
    try:
        with open('/proc/loadavg', 'r') as f:
            loadavg = f.read().strip()
        print(f"Load Average: {loadavg}")

        uptime_seconds = time.time() - time.time()  # This is not accurate, let's use /proc/uptime
        with open('/proc/uptime', 'r') as f:
            uptime_seconds = float(f.read().split()[0])

        uptime_days = int(uptime_seconds // 86400)
        uptime_hours = int((uptime_seconds % 86400) // 3600)
        uptime_minutes = int((uptime_seconds % 3600) // 60)
        print(f"Uptime: {uptime_days} days, {uptime_hours} hours, {uptime_minutes} minutes")
    except Exception as e:
        print(f"Error getting load/uptime: {str(e)}")

    print()

    # Environment Information
    print("ENVIRONMENT INFORMATION:")
    print("-" * 30)
    print(f"Current User: {os.getlogin()}")
    print(f"User ID: {os.getuid()}")
    print(f"Current Directory: {os.getcwd()}")
    print(f"Python Executable: {sys.executable}")
    print(f"Command Line Arguments: {sys.argv}")

    print()

    # Important Environment Variables
    print("IMPORTANT ENVIRONMENT VARIABLES:")
    print("-" * 30)
    important_vars = ['PATH', 'HOME', 'USER', 'SHELL', 'LANG', 'DISPLAY', 'XDG_SESSION_TYPE', 'TERM']
    for var in important_vars:
        value = os.environ.get(var, 'Not set')
        print(f"{var}: {value}")

    print()

    # Running Processes (top processes)
    print("TOP PROCESSES (by memory usage):")
    print("-" * 30)
    try:
        result = subprocess.run(['ps', 'aux', '--sort=-%mem'], capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            print("USER       PID %CPU %MEM    VSZ   RSS TTY      STAT START   TIME COMMAND")
            # Print header and first 10 processes
            for i, line in enumerate(lines):
                if i == 0:  # Header
                    continue
                elif i <= 10:  # First 10 processes
                    print(line)
                else:
                    break
        else:
            print("Could not get process information")
    except Exception as e:
        print(f"Error getting process info: {str(e)}")

    print()
    print("=" * 60)
    print("End of System Information Report")
    print("=" * 60)

if __name__ == "__main__":
    main()