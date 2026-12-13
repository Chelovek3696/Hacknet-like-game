from abc import ABC, abstractmethod
import config


class Command(ABC):
    name = ""
    usage = ""
    description = ""

    @abstractmethod
    def run(self, game, args):
        ...


class HelpCmd(Command):
    name = "help"
    usage = "help [command]"
    description = "Список команд или справка по одной."

    def run(self, game, args):
        if args:
            cmd = game.commands.get(args[0].lower())
            if not cmd:
                game.print(f"Нет справки для '{args[0]}'.", config.ERROR)
                return
            game.print(f"{cmd.name} — {cmd.description}", config.FG)
            game.print(f"Использование: {cmd.usage}", config.DIM)
            return
        game.print("Доступные команды:", config.HIGHLIGHT)
        for c in sorted(game.commands.values(), key=lambda x: x.name):
            game.print(f"  {c.name:<12} {c.description}", config.FG)


class ScanCmd(Command):
    name = "scan"
    usage = "scan"
    description = "Сканировать локальную сеть."

    def run(self, game, args):
        game.print("Сканирую 10.0.0.0/24 ...", config.DIM)
        for s in game.session.servers.values():
            s.discovered = True
            marker = "►" if s is game.session.current_server else " "
            if s.cracked:
                status, color = "CRACKED", config.HIGHLIGHT
            elif s.is_open():
                status, color = "OPEN", config.SUCCESS
            else:
                status, color = "LOCKED", config.ERROR
            game.print(f" {marker} {s.ip:<12} {s.name:<15} [{status}]", color)


class ConnectCmd(Command):
    name = "connect"
    usage = "connect <ip> [password]"
    description = "Подключиться к серверу."

    def run(self, game, args):
        if not args:
            game.print(f"Использование: {self.usage}", config.ERROR)
            return
        ip = args[0]
        pwd = args[1] if len(args) > 1 else None
        server = game.session.servers.get(ip)
        if not server:
            game.print(f"Нет маршрута к {ip}", config.ERROR)
            return
        if server is game.session.current_server:
            game.print("Уже подключены.", config.DIM)
            return
        if not server.is_open():
            if pwd is None:
                game.print(f"Требуется пароль для {server.name}.", config.ERROR)
                return
            if pwd != server.password:
                game.print("Доступ запрещён.", config.ERROR)
                return
        game.session.current_server = server
        game.session.current_dir = server.root
        game.print(f"Подключено: {server.name} ({server.ip}).", config.SUCCESS)


class DisconnectCmd(Command):
    name = "disconnect"
    usage = "disconnect"
    description = "Вернуться на домашний сервер."

    def run(self, game, args):
        home = game.session.servers[game.session.home_ip]
        if game.session.current_server is home:
            game.print("Вы уже дома.", config.DIM)
            return
        game.session.current_server = home
        game.session.current_dir = home.root
        game.print("Отключено. Возврат на home.", config.SUCCESS)


class LsCmd(Command):
    name = "ls"
    usage = "ls"
    description = "Список файлов и папок."

    def run(self, game, args):
        d = game.session.current_dir
        items = [(n + "/", config.SUCCESS) for n in sorted(d.dirs)]
        items += [(n, config.FG) for n in sorted(d.files)]
        if not items:
            game.print("(пусто)", config.DIM)
            return
        for name, color in items:
            game.print(f"  {name}", color)


class CdCmd(Command):
    name = "cd"
    usage = "cd <dir>"
    description = "Сменить каталог (.. — вверх, / — в корень)."

    def run(self, game, args):
        if not args or args[0] == "/":
            game.session.current_dir = game.session.current_server.root
            return
        target = args[0]
        if target == "..":
            if game.session.current_dir.parent is not None:
                game.session.current_dir = game.session.current_dir.parent
            return
        if target in game.session.current_dir.dirs:
            game.session.current_dir = game.session.current_dir.dirs[target]
        else:
            game.print(f"Нет такой папки: {target}", config.ERROR)


class PwdCmd(Command):
    name = "pwd"
    usage = "pwd"
    description = "Показать текущий путь."

    def run(self, game, args):
        game.print(game.session.current_dir.path(), config.FG)


class CatCmd(Command):
    name = "cat"
    usage = "cat <file>"
    description = "Прочитать файл."

    def run(self, game, args):
        if not args:
            game.print(f"Использование: {self.usage}", config.ERROR)
            return
        f = game.session.current_dir.files.get(args[0])
        if not f:
            game.print(f"Нет такого файла: {args[0]}", config.ERROR)
            return
        game.print(f.content, config.FG)
        game.session.read_file(f)


class CrackCmd(Command):
    name = "crack"
    usage = "crack <ip>"
    description = "Попытаться взломать слабый файрвол."

    def run(self, game, args):
        if not args:
            game.print(f"Использование: {self.usage}", config.ERROR)
            return
        s = game.session.servers.get(args[0])
        if not s:
            game.print("Неизвестный хост.", config.ERROR)
            return
        if s.password is None:
            game.print("Файрвола нет — ломать нечего.", config.DIM)
            return
        if s.cracked:
            game.print("Уже взломан.", config.DIM)
            return
        if not s.crackable:
            game.print("Файрвол слишком силён. Ищите пароль.", config.ERROR)
            return
        s.cracked = True
        game.print(f"Файрвол {s.name} обойдён.", config.SUCCESS)


class ClearCmd(Command):
    name = "clear"
    usage = "clear"
    description = "Очистить терминал."

    def run(self, game, args):
        game.buffer.clear()


class ExitCmd(Command):
    name = "exit"
    usage = "exit"
    description = "Выйти из игры."

    def run(self, game, args):
        game.running = False


def build_registry():
    registry = {}
    for cls in (HelpCmd, ScanCmd, ConnectCmd, DisconnectCmd, LsCmd,
                CdCmd, PwdCmd, CatCmd, CrackCmd, ClearCmd, ExitCmd):
        cmd = cls()
        registry[cmd.name] = cmd
    return registry