from core.world import build_world


class Session:
    def __init__(self):
        self.servers, self.home_ip = build_world()
        self.current_server = self.servers[self.home_ip]
        self.current_dir = self.current_server.root
        self.won = False

    def connect(self, server):
        self.current_server = server
        self.current_dir = server.root

    def go_home(self):
        self.connect(self.servers[self.home_ip])

    def read_file(self, file):
        """Читает файл и возвращает его содержимое"""
        return file.content

    def check_victory(self, file):
        """Проверяет, является ли файл флагом"""
        if file.is_flag:
            self.won = True

    def get_prompt(self):
        return f"{self.current_server.name}:{self.current_dir.path()}$ "