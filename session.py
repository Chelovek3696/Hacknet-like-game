from core.world import build_world
from core.models import Email  # <--- ДОБАВЛЕНА ЭТА СТРОКА


class Session:
    def __init__(self):
        self.servers, self.home_ip = build_world()
        self.current_server = self.servers[self.home_ip]
        self.current_dir = self.current_server.root
        self.won = False

        # Hacknet Mechanics
        self.ram_max = 8
        self.ram_used = 0
        self.emails = []
        self.completed_missions = set()
        self._generate_emails()

    def _generate_emails(self):
        self.emails.append(Email(
            "Bit (Admin)", "Добро пожаловать в сеть",
            "Привет, стажер. Твоя первая задача: найди сервер 10.0.0.10,\n"
            "взломай его (порт SSH) и удали файл 'evidence.txt'.\n"
            "Для взлома используй утилиты: probe, sshcrack, porthack.\n"
            "Пиши 'email' чтобы читать почту.",
            mission_id="tutorial_1"
        ))

    def use_ram(self, amount):
        if self.ram_used + amount <= self.ram_max:
            self.ram_used += amount
            return True
        return False

    def free_ram(self, amount):
        self.ram_used = max(0, self.ram_used - amount)

    def connect(self, server):
        self.current_server = server
        self.current_dir = server.root

    def go_home(self):
        self.connect(self.servers[self.home_ip])

    def read_file(self, file):
        return file.content

    def check_victory(self, file):
        if file.is_flag:
            self.won = True

    def get_prompt(self):
        prefix = "root" if self.current_server.admin_access else "user"
        return f"{prefix}@{self.current_server.name}:{self.current_dir.path()}$ "