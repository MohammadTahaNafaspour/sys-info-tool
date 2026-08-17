import psutil
import wmi
import subprocess
import platform
import getpass
import os
import time


# ============================================================
# SYSTEM INFORMATION
# ============================================================

os_name = platform.system()
os_release = platform.release()
os_version = platform.version()
architecture = platform.architecture()[0]
computer_name = platform.node()
user_name = getpass.getuser()
python_version = platform.python_version()


# ============================================================
# CPU INFORMATION
# ============================================================

cores = psutil.cpu_count(logical=False)
threads = psutil.cpu_count(logical=True)

frequency_info = psutil.cpu_freq()

if frequency_info:
    frequency = frequency_info.current
else:
    frequency = 0


# ============================================================
# GPU INFORMATION
# ============================================================

w = wmi.WMI()

gpu_name = "N/A"
vram_gb = None

for gpu in w.Win32_VideoController():

    if gpu.Name:
        gpu_name = gpu.Name

    if gpu.AdapterRAM:
        vram_gb = gpu.AdapterRAM / (1024 ** 3)

    break


# ============================================================
# GPU USAGE
# ============================================================

def get_gpu_usage():

    try:

        result = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=utilization.gpu",
                "--format=csv,noheader,nounits"
            ],
            capture_output=True,
            text=True
        )

        if result.returncode == 0:

            value = result.stdout.strip()

            if value:
                return int(value)

    except (FileNotFoundError, ValueError):

        pass

    return None


# ============================================================
# GPU MEMORY
# ============================================================

def get_gpu_memory():

    try:

        result = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=memory.total,memory.used,memory.free",
                "--format=csv,noheader,nounits"
            ],
            capture_output=True,
            text=True
        )

        if result.returncode == 0:

            values = result.stdout.strip().split(",")

            total = int(values[0])
            used = int(values[1])
            free = int(values[2])

            return total, used, free

    except (FileNotFoundError, ValueError):

        pass

    return None


# ============================================================
# DISK
# ============================================================

disk = psutil.disk_usage("C:\\")


# ============================================================
# NETWORK
# ============================================================

network = psutil.net_io_counters(pernic=True)

if "Wi-Fi" not in network:

    print("Wi-Fi interface was not found.")
    print("\nAvailable interfaces:")

    for interface in network:
        print("-", interface)

    quit()


old_download = network["Wi-Fi"].bytes_recv
old_upload = network["Wi-Fi"].bytes_sent


# ============================================================
# TERMINAL UI
# ============================================================

WIDTH = 70


def clear_screen():

    os.system("cls")


def print_header(title):

    print("=" * WIDTH)
    print()
    print(title.center(WIDTH))
    print()
    print("=" * WIDTH)


def print_section(title):

    print()
    print(title)
    print("-" * WIDTH)
    print()


# ============================================================
# STATIC INFORMATION
# ============================================================

clear_screen()

print_header("SYSTEM INFO TOOL v1.0")

print_section("SYSTEM")

print(f"OS            {os_name} {os_release}")
print(f"Version       {os_version}")
print(f"Architecture  {architecture}")
print(f"Computer      {computer_name}")
print(f"User          {user_name}")
print(f"Python        {python_version}")


print_section("PROCESSOR")

print(f"Cores         {cores}")
print(f"Threads       {threads}")
print(f"Frequency     {frequency:.0f} MHz")


print_section("GRAPHICS")

print(f"GPU           {gpu_name}")

if vram_gb:
    print(f"VRAM          {vram_gb:.2f} GB")
else:
    print("VRAM          N/A")


print_section("STORAGE")

total_disk = disk.total / (1024 ** 3)
used_disk = disk.used / (1024 ** 3)
free_disk = disk.free / (1024 ** 3)

print(f"Drive         C:")
print(f"Total         {total_disk:.2f} GB")
print(f"Used          {used_disk:.2f} GB")
print(f"Free          {free_disk:.2f} GB")
print(f"Usage         {disk.percent:.1f}%")


print_section("NETWORK")

print("Interface     Wi-Fi")
print()


print("=" * WIDTH)
print()
print("LIVE MONITOR".center(WIDTH))
print()
print("=" * WIDTH)
print()


# ============================================================
# LIVE MONITOR
# ============================================================

while True:

    try:

        # CPU

        cpu_usage = psutil.cpu_percent(interval=1)


        # RAM

        ram = psutil.virtual_memory()

        total_ram = ram.total / (1024 ** 3)
        used_ram = ram.used / (1024 ** 3)
        available_ram = ram.available / (1024 ** 3)


        # DISK

        disk = psutil.disk_usage("C:\\")

        used_disk = disk.used / (1024 ** 3)


        # NETWORK

        new_network = psutil.net_io_counters(pernic=True)

        new_download = new_network["Wi-Fi"].bytes_recv
        new_upload = new_network["Wi-Fi"].bytes_sent

        download = new_download - old_download
        upload = new_upload - old_upload

        download_mbps = (download * 8) / 1_000_000
        upload_mbps = (upload * 8) / 1_000_000

        old_download = new_download
        old_upload = new_upload


        # GPU

        gpu_usage = get_gpu_usage()
        gpu_memory = get_gpu_memory()


        if gpu_usage is None:
            gpu_usage_text = "N/A"
        else:
            gpu_usage_text = f"{gpu_usage}%"


        if gpu_memory:

            gpu_total, gpu_used, gpu_free = gpu_memory

            gpu_memory_text = (
                f"{gpu_used} / {gpu_total} MB"
            )

        else:

            gpu_memory_text = "N/A"


        # ====================================================
        # PROGRESS BARS
        # ====================================================

        def bar(percent, length=20):

            filled = int(percent / 100 * length)

            return "█" * filled + "░" * (length - filled)


        cpu_bar = bar(cpu_usage)

        ram_bar = bar(ram.percent)

        disk_bar = bar(disk.percent)


        if gpu_usage is not None:
            gpu_bar = bar(gpu_usage)
        else:
            gpu_bar = "N/A"


        # ====================================================
        # DISPLAY
        # ====================================================

        clear_screen()

        print_header("SYSTEM INFO TOOL v1.0")

        print_section("SYSTEM")

        print(f"OS            {os_name} {os_release}")
        print(f"Version       {os_version}")
        print(f"Architecture  {architecture}")
        print(f"Computer      {computer_name}")
        print(f"User          {user_name}")
        print(f"Python        {python_version}")


        print_section("PROCESSOR")

        print(f"Usage         {cpu_usage:.1f}%")
        print(f"Cores         {cores}")
        print(f"Threads       {threads}")
        print(f"Frequency     {frequency:.0f} MHz")


        print_section("MEMORY")

        print(f"Total         {total_ram:.2f} GB")
        print(f"Used          {used_ram:.2f} GB")
        print(f"Available     {available_ram:.2f} GB")
        print(f"Usage         {ram.percent:.1f}%")


        print_section("GRAPHICS")

        print(f"GPU           {gpu_name}")
        print(f"GPU Usage     {gpu_usage_text}")
        print(f"VRAM          {gpu_memory_text}")


        print_section("STORAGE")

        print(f"Drive         C:")
        print(f"Total         {total_disk:.2f} GB")
        print(f"Used          {used_disk:.2f} GB")
        print(f"Free          {free_disk:.2f} GB")
        print(f"Usage         {disk.percent:.1f}%")


        print_section("NETWORK")

        print("Interface     Wi-Fi")
        print(f"Download      ↓ {download_mbps:.2f} Mb/s")
        print(f"Upload        ↑ {upload_mbps:.2f} Mb/s")


        print()
        print("=" * WIDTH)
        print()
        print("LIVE MONITOR".center(WIDTH))
        print()
        print("=" * WIDTH)
        print()

        print(f"CPU      [{cpu_bar}] {cpu_usage:5.1f}%")
        print(f"RAM      [{ram_bar}] {ram.percent:5.1f}%")

        if gpu_usage is not None:
            print(f"GPU      [{gpu_bar}] {gpu_usage:5.1f}%")
        else:
            print(f"GPU      [N/A]")

        print(f"DISK     [{disk_bar}] {disk.percent:5.1f}%")

        print()

        print(f"VRAM     {gpu_memory_text}")

        print()

        print(f"↓ Download    {download_mbps:.2f} Mb/s")
        print(f"↑ Upload      {upload_mbps:.2f} Mb/s")

        print()

        print("-" * WIDTH)
        print()
        print("● System Monitoring Active")
        print("Press CTRL+C to stop")

    except KeyboardInterrupt:

        clear_screen()

        print("=" * WIDTH)
        print()
        print("SYSTEM MONITORING STOPPED".center(WIDTH))
        print()
        print("=" * WIDTH)

        break