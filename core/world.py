from core.models import Server


def build_world():
    home_ip = "10.0.0.1"
    home = Server("home", home_ip)
    home.admin_access = True  # Свой комп открыт

    # Утилиты хакера
    home.root.add_file("probe.exe", "Сканирует порты сервера.", is_exe=True, exe_cost=1)
    home.root.add_file("sshcrack.exe", "Взламывает SSH (нужен словарь паролей).", is_exe=True, exe_cost=2)
    home.root.add_file("porthack.exe", "Универсальный взлом всех портов.", is_exe=True, exe_cost=5)

    home.root.add_file("readme.txt", "ЦЕЛЬ: взломать 10.0.0.10 и удалить evidence.txt")

    target = Server("target-server", "10.0.0.10", security_level=2)
    target.open_ports = ["ssh", "http"]
    target.root.add_file("evidence.txt", "Секретные логи...")
    target.root.add_file("notes.txt", "Этот сервер использует уязвимый SSH.")

    servers = {s.ip: s for s in (home, target)}
    return servers, home_ip