from core.models import Server


def build_world():
    home_ip = "10.0.0.1"
    home = Server("home", home_ip)
    home.root.add_file(
        "readme.txt",
        "Добро пожаловать, оператор.\n\n"
        "Команды: help, scan, connect, disconnect, ls, cd, cat, pwd, crack, clear, exit\n\n"
        "ЦЕЛЬ: найти FLAG на сервере 10.0.0.30 (admin-panel).\n\n"
        "Подсказки:\n"
        "- 'scan' — найти машины в сети.\n"
        "- 'crack <ip>' — обойти слабый файрвол.\n"
        "- Сильный файрвол требует пароль — ищите его в файлах.",
    )
    home.root.add_file(
        "notes.txt",
        "Заметки:\n"
        "- Начни с mail-server (10.0.0.10) — он открыт.\n"
        "- Его хозяин болтлив и всё сливает.",
    )

    mail = Server("mail-server", "10.0.0.10")
    mail.root.add_file(
        "inbox.txt",
        "От: boss@corp\n"
        "Тема: пароли\n\n"
        "Напоминание: смени пароль db-server. 'hunter2' — небезопасно!\n"
        "Файрвол там слабый, но лучше не рассчитывать на взлом.",
    )
    mail.root.add_file(
        "diary.txt",
        "Дорогой дневник,\n\n"
        "Наконец настроил db-server (10.0.0.20). Пароль: 'hunter2'.\n"
        "Да, слабый, но файрвол можно взломать как запасной вариант.\n\n"
        "Слышал, у admin-panel (10.0.0.30) СИЛЬНЫЙ файрвол.\n"
        "Пароль: 'adm1n_s3cr3t'. Никому не говори!",
    )
    mail.root.add_dir("archive").add_file(
        "old.txt", "Тут ничего интересного. Иди дальше."
    )

    db = Server("db-server", "10.0.0.20", password="hunter2", crackable=True)
    db.root.add_file(
        "notes.txt",
        "admin-panel находится на 10.0.0.30.\n"
        "Файрвол сильный — только по паролю: adm1n_s3cr3t\n"
        "(Взял из дневника босса.)",
    )
    db.root.add_file(
        "users.txt",
        "Пользователи:\n- admin (?)\n- guest (без пароля)\n- root (отключён)",
    )

    admin = Server(
        "admin-panel", "10.0.0.30",
        password="adm1n_s3cr3t", crackable=False,
    )
    admin.root.add_file(
        "flag.txt",
        "FLAG{w3lc0m3_t0_th3_und3rgr0und}\n\n"
        "Ты нашёл его. Отличная работа, хакер.",
        is_flag=True,
    )
    admin.root.add_file("log.txt", "Подозрительной активности нет... пока что.")

    servers = {s.ip: s for s in (home, mail, db, admin)}
    return servers, home_ip