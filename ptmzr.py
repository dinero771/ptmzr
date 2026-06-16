import os
import ctypes
import sys
import winreg
import json
import time

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def set_reg_dword(root, subkey, value_name, value_data):
    try:
        key = winreg.CreateKeyEx(root, subkey, 0, winreg.KEY_SET_VALUE)
        winreg.SetValueEx(key, value_name, 0, winreg.REG_DWORD, value_data)
        winreg.CloseKey(key)
        return True
    except Exception:
        return False

def set_reg_string(root, subkey, value_name, value_data):
    try:
        key = winreg.CreateKeyEx(root, subkey, 0, winreg.KEY_SET_VALUE)
        winreg.SetValueEx(key, value_name, 0, winreg.REG_SZ, value_data)
        winreg.CloseKey(key)
        return True
    except Exception:
        return False

def set_reg_binary(root, subkey, value_name, value_data):
    try:
        key = winreg.CreateKeyEx(root, subkey, 0, winreg.KEY_SET_VALUE)
        winreg.SetValueEx(key, value_name, 0, winreg.REG_BINARY, value_data)
        winreg.CloseKey(key)
        return True
    except Exception:
        return False

def optimize_network():
    subkey = r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters\Interfaces"
    try:
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, subkey, 0, winreg.KEY_ENUMERATE_SUB_KEYS | winreg.KEY_SET_VALUE)
        index = 0
        while True:
            try:
                interface_name = winreg.EnumKey(key, index)
                full_path = rf"{subkey}\{interface_name}"
                winreg.SetKeyValue(winreg.HKEY_LOCAL_MACHINE, full_path, "TcpAckFrequency", winreg.REG_DWORD, 1)
                winreg.SetKeyValue(winreg.HKEY_LOCAL_MACHINE, full_path, "TCPNoDelay", winreg.REG_DWORD, 1)
                index += 1
            except OSError:
                break
        winreg.CloseKey(key)
    except Exception:
        pass

def optimize_roblox():
    local_appdata = os.environ.get("LOCALAPPDATA")
    if not local_appdata:
        return
    roblox_versions_path = os.path.join(local_appdata, "Roblox", "Versions")
    if not os.path.exists(roblox_versions_path):
        return
    for folder in os.listdir(roblox_versions_path):
        folder_path = os.path.join(roblox_versions_path, folder)
        if os.path.isdir(folder_path) and "RobloxPlayerBeta.exe" in os.listdir(folder_path):
            settings_dir = os.path.join(folder_path, "ClientSettings")
            os.makedirs(settings_dir, exist_ok=True)
            flags = {
                "FFlagDebugDisableTelemetryV2": "True",
                "FFlagBaseNetworkMetricsTelemetry": "False",
                "FIntFrameRateLimit": "9999",
                "FFlagAbuseReportScreenshot": "False",
                "FFlagParallelHumanoidManager2": "True",
                "FFlagPreloadAllFonts": "True"
            }
            with open(os.path.join(settings_dir, "ClientAppSettings.json"), "w") as f:
                json.dump(flags, f, indent=2)

def optimize_monitor():
    set_reg_dword(winreg.HKEY_CURRENT_USER, r"System\GameConfigStore", "GameDVR_FSEBehaviorMode", 2)
    set_reg_dword(winreg.HKEY_CURRENT_USER, r"System\GameConfigStore", "GameDVR_Enabled", 0)
    set_reg_dword(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\PolicyManager\default\ApplicationManagement\AllowGameDVR", "value", 0)

def optimize_keyboard():
    kb_key = r"Control Panel\Keyboard"
    set_reg_string(winreg.HKEY_CURRENT_USER, kb_key, "KeyboardDelay", "0")
    set_reg_string(winreg.HKEY_CURRENT_USER, kb_key, "KeyboardSpeed", "31")
    acc_key = r"Control Panel\Accessibility\Keyboard Response"
    set_reg_string(winreg.HKEY_CURRENT_USER, acc_key, "AutoRepeatDelay", "200")
    set_reg_string(winreg.HKEY_CURRENT_USER, acc_key, "AutoRepeatRate", "6")
    set_reg_string(winreg.HKEY_CURRENT_USER, acc_key, "BounceTime", "0")
    set_reg_string(winreg.HKEY_CURRENT_USER, acc_key, "DelayBeforeAcceptance", "0")
    set_reg_string(winreg.HKEY_CURRENT_USER, acc_key, "Flags", "59")

def optimize_mouse():
    mouse_key = r"Control Panel\Mouse"
    set_reg_string(winreg.HKEY_CURRENT_USER, mouse_key, "MouseSpeed", "0")
    set_reg_string(winreg.HKEY_CURRENT_USER, mouse_key, "MouseThreshold1", "0")
    set_reg_string(winreg.HKEY_CURRENT_USER, mouse_key, "MouseThreshold2", "0")
    mouse_curve = bytes([
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x02, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x03, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x04, 0x00, 0x00, 0x00, 0x00, 0x00
    ])
    set_reg_binary(winreg.HKEY_CURRENT_USER, mouse_key, "SmoothMouseXCurve", mouse_curve)
    set_reg_binary(winreg.HKEY_CURRENT_USER, mouse_key, "SmoothMouseYCurve", mouse_curve)
    set_reg_dword(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Services\USB\Parameters", "DisableSelectiveSuspend", 1)

def show_progress():
    for i in range(101):
        sys.stdout.write(f"\r{i}%")
        sys.stdout.flush()
        time.sleep(0.015)
    print()

if __name__ == "__main__":
    if not is_admin():
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(sys.argv), None, 1)
        sys.exit()

    env_subkey = r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"
    if set_reg_string(winreg.HKEY_LOCAL_MACHINE, env_subkey, "_JAVA_OPTIONS", "-Djava.net.preferIPv4Stack=true"):
        ctypes.windll.user32.SendMessageTimeoutW(0xFFFF, 0x001A, 0, "Environment", 0x0002, 5000, None)

    set_reg_dword(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile", "NetworkThrottlingIndex", 0xFFFFFFFF)
    set_reg_dword(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile", "SystemResponsiveness", 0)
    set_reg_dword(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters", "KeepAliveTime", 300000)

    games_task_key = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games"
    set_reg_string(winreg.HKEY_LOCAL_MACHINE, games_task_key, "GPU Priority", "8")
    set_reg_string(winreg.HKEY_LOCAL_MACHINE, games_task_key, "Priority", "6")
    set_reg_dword(winreg.HKEY_LOCAL_MACHINE, games_task_key, "Scheduling Category", 3)
    set_reg_string(winreg.HKEY_LOCAL_MACHINE, games_task_key, "SFIO Priority", "High")

    optimize_network()
    optimize_roblox()
    optimize_monitor()
    optimize_keyboard()
    optimize_mouse()
    show_progress()
