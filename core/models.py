class File:
    def __init__(self, name, content, is_flag=False):
        self.name = name
        self.content = content
        self.is_flag = is_flag


class Directory:
    def __init__(self, name, parent=None):
        self.name = name
        self.parent = parent
        self.files = {}
        self.dirs = {}

    def add_file(self, name, content, is_flag=False):
        self.files[name] = File(name, content, is_flag)
        return self

    def add_dir(self, name):
        d = Directory(name, self)
        self.dirs[name] = d
        return d

    def path(self):
        if self.parent is None:
            return "/"
        parts = []
        d = self
        while d.parent is not None:
            parts.append(d.name)
            d = d.parent
        return "/" + "/".join(reversed(parts))


class Server:
    def __init__(self, name, ip, password=None, crackable=False):
        self.name = name
        self.ip = ip
        self.password = password
        self.crackable = crackable
        self.root = Directory("root")
        self.discovered = False
        self.cracked = False

    def is_open(self):
        return self.password is None or self.cracked