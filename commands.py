from abc import ABC, abstractmethod
import config


class Command(ABC):
    name = ""
    usage = ""
    description = ""

    @abstractmethod
    def execute(self, context, args):
        ...


class HelpCmd(Command):
    name = "help"
    usage = "help [command]"
    description = "Список команд или справка по одной."

    def execute(self, context, args):
        if args:
            cmd = context.commands.get(args[0].lower())
            if not cmd:
                context.output.error(f"Нет справки для '{args[0]}'.")
                return
            context.print(f"{cmd.name} — {cmd.description}")
            context.output.info(f"Использование: {cmd.usage}")
            return

        context.output.highlight("Доступные команды:")
        for c in sorted(context.commands.values(), key=lambda x: x.name):
            context.print(f"  {c.name:<12} {c.description}")


class ScanCmd(Command):
    name = "scan"
    usage = "scan"
    description = "Сканировать локальную сеть."

    def execute(self, context, args):
        context.output.info("Сканирую 10.0.0.0/24 ...")
        for s in context.session.servers.values():
            s.discovered = True
            marker = "►" if s is context.session.current_server else " "
            if s.cracked:
                status, color = "CRACKED", config.HIGHLIGHT
            elif s.is_open():
                status, color = "OPEN", config.SUCCESS
            else:
                status, color = "LOCKED", config.ERROR
            context.print(f" {marker} {s.ip:<12} {s.name:<15} [{status}]", color)


class ConnectCmd(Command):
    name = "connect"
    usage = "connect <ip> [password]"
    description = "Подключиться к серверу."

    def execute(self, context, args):
        if not args:
            context.output.error(f"Использование: {self.usage}")
            return

        ip = args[0]
        pwd = args[1] if len(args) > 1 else None
        server = context.session.servers.get(ip)

        if not server:
            context.output.error(f"Нет маршрута к {ip}")
            return

        if server is context.session.current_server:
            context.output.info("Уже подключены.")
            return

        if not server.is_open():
            if pwd is None:
                context.output.error(f"Требуется пароль для {server.name}.")
                return
            if pwd != server.password:
                context.output.error("Доступ запрещён.")
                return

        context.session.connect(server)
        context.output.success(f"Подключено: {server.name} ({server.ip}).")


class DisconnectCmd(Command):
    name = "disconnect"
    usage = "disconnect"
    description = "Вернуться на домашний сервер."

    def execute(self, context, args):
        home = context.session.servers[context.session.home_ip]
        if context.session.current_server is home:
            context.output.info("Вы уже дома.")
            return

        context.session.go_home()
        context.output.success("Отключено. Возврат на home.")


class LsCmd(Command):
    name = "ls"
    usage = "ls"
    description = "Список файлов и папок."

    def execute(self, context, args):
        d = context.session.current_dir
        items = [(n + "/", config.SUCCESS) for n in sorted(d.dirs)]
        items += [(n, config.FG) for n in sorted(d.files)]

        if not items:
            context.output.info("(пусто)")
            return

        for name, color in items:
            context.print(f"  {name}", color)


class CdCmd(Command):
    name = "cd"
    usage = "cd <dir>"
    description = "Сменить каталог (.. — вверх, / — в корень)."

    def execute(self, context, args):
        if not args or args[0] == "/":
            context.session.current_dir = context.session.current_server.root
            return

        target = args[0]
        if target == "..":
            if context.session.current_dir.parent is not None:
                context.session.current_dir = context.session.current_dir.parent
            return

        if target in context.session.current_dir.dirs:
            context.session.current_dir = context.session.current_dir.dirs[target]
        else:
            context.output.error(f"Нет такой папки: {target}")


class PwdCmd(Command):
    name = "pwd"
    usage = "pwd"
    description = "Показать текущий путь."

    def execute(self, context, args):
        context.print(context.session.current_dir.path())


class CatCmd(Command):
    name = "cat"
    usage = "cat <file>"
    description = "Прочитать файл."

    def execute(self, context, args):
        if not args:
            context.output.error(f"Использование: {self.usage}")
            return

        f = context.session.current_dir.files.get(args[0])
        if not f:
            context.output.error(f"Нет такого файла: {args[0]}")
            return

        content = context.session.read_file(f)
        context.print(content)
        context.session.check_victory(f)


class CrackCmd(Command):
    name = "crack"
    usage = "crack <ip>"
    description = "Попытаться взломать слабый файрвол."

    def execute(self, context, args):
        if not args:
            context.output.error(f"Использование: {self.usage}")
            return

        s = context.session.servers.get(args[0])
        if not s:
            context.output.error("Неизвестный хост.")
            return

        if s.password is None:
            context.output.info("Файрвола нет — ломать нечего.")
            return

        if s.cracked:
            context.output.info("Уже взломан.")
            return

        if not s.crackable:
            context.output.error("Файрвол слишком силён. Ищите пароль.")
            return

        s.cracked = True
        context.output.success(f"Файрвол {s.name} обойдён.")


class ClearCmd(Command):
    name = "clear"
    usage = "clear"
    description = "Очистить терминал."

    def execute(self, context, args):
        context.output.clear()


class ExitCmd(Command):
    name = "exit"
    usage = "exit"
    description = "Выйти из игры."

    def execute(self, context, args):
        context.stop()


def build_registry():
    registry = {}
    for cls in (
            HelpCmd, ScanCmd, ConnectCmd, DisconnectCmd, LsCmd,
            CdCmd, PwdCmd, CatCmd, CrackCmd, ClearCmd, ExitCmd,
    ):
        cmd = cls()
        registry[cmd.name] = cmd
    return registry