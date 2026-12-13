class File:
    def __init__(self, name, content, is_flag=False, is_exe=False, exe_cost=0):
        self.name = name
        self.content = content
        self.is_flag = is_flag
        self.is_exe = is_exe
        self.exe_cost = exe_cost  # Сколько ОЗУ требует программа

class Directory:
    def __init__(self, name, parent=None):
        self.name = name
        self.parent = parent
        self.files = {}
        self.dirs = {}

    def add_file(self, name, content, is_flag=False, is_exe=False, exe_cost=0):
        self.files[name] = File(name, content, is_flag, is_exe, exe_cost)
        return self

    def add_dir(self, name):
        d = Directory(name, self)
        self.dirs[name] = d
        return d

    def path(self):
        if self.parent is None: return "/"
        parts, d = [], self
        while d.parent is not None:
            parts.append(d.name)
            d = d.parent
        return "/" + "/".join(reversed(parts))

class Server:
    def __init__(self, name, ip, security_level=1):
        self.name = name
        self.ip = ip
        self.security_level = security_level
        self.root = Directory("root")
        self.discovered = False
        self.admin_access = False  # Получен ли рут-доступ
        self.open_ports = []       # ["ssh", "ftp", "smtp", "http", "sql"]

    def is_open(self):
        return self.admin_access

class Email:
    def __init__(self, sender, subject, body, mission_id=None):
        self.sender = sender
        self.subject = subject
        self.body = body
        self.mission_id = mission_id
        self.read = False