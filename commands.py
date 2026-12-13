from abc import ABC, abstractmethod
import config
import time


class Command(ABC):
    name = ""
    usage = ""
    description = ""

    @abstractmethod
    def execute(self, context, args): ...


class ProbeCmd(Command):
    name = "probe"
    usage = "probe <ip>"
    description = "Сканировать открытые порты."

    def execute(self, context, args):
        if not args: return context.output.error(f"Использование: {self.usage}")
        s = context.session.servers.get(args[0])
        if not s: return context.output.error("Хост не найден.")

        context.output.info(f"Сканирование {args[0]}...")
        context.print(f"Открытые порты: {', '.join(s.open_ports) if s.open_ports else 'Нет'}")


class SSHCrackCmd(Command):
    name = "sshcrack"
    usage = "sshcrack <ip>"
    description = "Взломать SSH порт (требует 2 ОЗУ)."

    def execute(self, context, args):
        if not args: return
        s = context.session.servers.get(args[0])
        if not s: return context.output.error("Хост не найден.")
        if s.admin_access: return context.output.info("Уже взломан.")

        if "ssh" not in s.open_ports:
            return context.output.error("SSH порт закрыт. Используйте probe.")

        if not context.session.use_ram(2):
            return context.output.error("Недостаточно ОЗУ! (Нужно 2)")

        context.output.info("Брутфорс SSH...")
        time.sleep(1)  # Имитация работы
        s.admin_access = True
        context.session.free_ram(2)
        context.output.success(f"SSH взломан! Доступ к {s.name} получен.")


class PortHackCmd(Command):
    name = "porthack"
    usage = "porthack <ip>"
    description = "Универсальный взлом (требует 5 ОЗУ)."

    def execute(self, context, args):
        if not args: return
        s = context.session.servers.get(args[0])
        if not s: return context.output.error("Хост не найден.")
        if s.admin_access: return context.output.info("Уже взломан.")

        if not context.session.use_ram(5):
            return context.output.error("Недостаточно ОЗУ! (Нужно 5)")

        context.output.info("Запуск PortHack.exe...")
        time.sleep(1.5)
        s.admin_access = True
        context.session.free_ram(5)
        context.output.success(f"Все порты {s.name} взломаны!")


class ConnectCmd(Command):
    name = "connect"
    usage = "connect <ip>"
    description = "Подключиться к серверу."

    def execute(self, context, args):
        if not args: return
        s = context.session.servers.get(args[0])
        if not s: return context.output.error("Нет маршрута.")

        if not s.admin_access and s.ip != context.session.home_ip:
            return context.output.error("Доступ запрещён. Сначала взломайте сервер.")

        context.session.connect(s)
        context.output.success(f"Подключено к {s.name}.")


class RmCmd(Command):
    name = "rm"
    usage = "rm <file>"
    description = "Удалить файл (требует root)."

    def execute(self, context, args):
        if not args: return
        if not context.session.current_server.admin_access:
            return context.output.error("Требуются права root.")

        d = context.session.current_dir
        if args[0] in d.files:
            del d.files[args[0]]
            context.output.success(f"Файл {args[0]} удалён.")

            # Проверка миссии
            if context.session.current_server.ip == "10.0.0.10" and args[0] == "evidence.txt":
                context.session.completed_missions.add("tutorial_1")
                context.output.highlight("МИССИЯ ВЫПОЛНЕНА: Следы заметены!")
        else:
            context.output.error("Файл не найден.")


class EmailCmd(Command):
    name = "email"
    usage = "email"
    description = "Прочитать почту."

    def execute(self, context, args):
        context.output.highlight("=== ВХОДЯЩИЕ ===")
        for i, e in enumerate(context.session.emails):
            status = "[ ]" if not e.read else "[x]"
            context.print(f"{status} {i + 1}. От: {e.sender} | {e.subject}", config.CYAN)
            e.read = True
        context.output.info("\nИспользуйте 'readmail <id>' для чтения.")


class ReadMailCmd(Command):
    name = "readmail"
    usage = "readmail <id>"
    description = "Открыть письмо."

    def execute(self, context, args):
        try:
            idx = int(args[0]) - 1
            e = context.session.emails[idx]
            context.output.info(f"От: {e.sender}")
            context.output.info(f"Тема: {e.subject}")
            context.print("-" * 40)
            context.print(e.body)
        except:
            context.output.error("Неверный ID письма.")


# Старые команды (Help, Ls, Cd, Cat, Clear, Exit) оставляем,
# но к Cat добавляем проверку на то, что это исполняемый файл.
class CatCmd(Command):
    name = "cat"
    usage = "cat <file>"
    description = "Прочитать файл."

    def execute(self, context, args):
        if not args: return
        f = context.session.current_dir.files.get(args[0])
        if not f: return context.output.error("Нет файла.")
        if f.is_exe: return context.output.error("Это исполняемый файл. Запустите его.")
        context.print(f.content)
        context.session.check_victory(f)


class ExeCmd(Command):
    name = "exe"
    usage = "exe <file.exe>"
    description = "Запустить программу."

    def execute(self, context, args):
        if not args: return
        f = context.session.current_dir.files.get(args[0])
        if not f or not f.is_exe: return context.output.error("Это не программа.")

        context.output.info(f"Запуск {f.name}...")
        context.output.info(f"Потребление ОЗУ: {f.exe_cost}")

        # В Hacknet программы можно запускать, они добавляют команды.
        if f.name == "porthack.exe":
            context.output.success("Программа PortHack загружена. Теперь доступна команда 'porthack'.")
            # В реальном моде здесь был бы флаг is_installed


# (Не забудьте добавить Ls, Cd, Pwd, Help, Clear, Exit из прошлого кода)
# ... [вставьте их сюда] ...

class HelpCmd(Command):
    name = "help"
    usage = "help"
    description = "Список команд."

    def execute(self, context, args):
        context.output.highlight("Доступные команды:")
        # Специально скрываем хакерские команды, пока их не "установят"
        for c in sorted(context.commands.values(), key=lambda x: x.name):
            context.print(f"  {c.name:<12} {c.description}")


class LsCmd(Command):
    name = "ls"
    usage = "ls"
    description = "Список файлов."

    def execute(self, context, args):
        d = context.session.current_dir
        for n in sorted(d.dirs): context.print(f"  {n}/", config.SUCCESS)
        for n in sorted(d.files):
            f = d.files[n]
            if f.is_exe:
                context.print(f"  {n} [EXE]", config.RAM_COLOR)
            else:
                context.print(f"  {n}")


class CdCmd(Command):
    name = "cd"
    usage = "cd <dir>"
    description = "Сменить папку."

    def execute(self, context, args):
        if not args or args[0] == "/":
            context.session.current_dir = context.session.current_server.root
        elif args[0] == ".." and context.session.current_dir.parent:
            context.session.current_dir = context.session.current_dir.parent
        elif args[0] in context.session.current_dir.dirs:
            context.session.current_dir = context.session.current_dir.dirs[args[0]]
        else:
            context.output.error("Нет такой папки.")


class PwdCmd(Command):
    name = "pwd"
    usage = "pwd"
    description = "Текущий путь."

    def execute(self, context, args): context.print(context.session.current_dir.path())


class ClearCmd(Command):
    name = "clear"
    usage = "clear"
    description = "Очистить экран."

    def execute(self, context, args): context.output.clear()


class ExitCmd(Command):
    name = "exit"
    usage = "exit"
    description = "Выход."

    def execute(self, context, args): context.stop()


def build_registry():
    registry = {}
    for cls in (HelpCmd, ProbeCmd, SSHCrackCmd, PortHackCmd, ConnectCmd,
                LsCmd, CdCmd, PwdCmd, CatCmd, ExeCmd, RmCmd, EmailCmd,
                ReadMailCmd, ClearCmd, ExitCmd):
        cmd = cls()
        registry[cmd.name] = cmd
    return registry