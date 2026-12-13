import pygame
import config
from commands import build_registry
from core.input_controller import InputController
from core.command_context import CommandContext
from core.output_service import OutputService
from session import Session
from core.terminal import OutputBuffer, TerminalView


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((config.WIDTH, config.HEIGHT))
        pygame.display.set_caption("Hacknet Clone")
        self.clock = pygame.time.Clock()

        self.font = pygame.font.SysFont("consolas,couriernew,monospace", 16)
        self.header_font = pygame.font.SysFont("consolas,couriernew,monospace", 20, bold=True)

        self.view = TerminalView(self.screen, self.font, self.header_font)
        self.buffer = OutputBuffer(self.font, config.WIDTH - 30)

        self.session = Session()
        self.input_controller = InputController()
        self.output_service = OutputService(self.buffer)
        self.context = CommandContext(self.session, self.output_service)
        self.commands = build_registry()
        self.context.commands = self.commands

        self.cursor_visible = True
        self.cursor_timer = 0
        self.victory_shown = False

        self._show_welcome()

    def _show_welcome(self):
        self.output_service.append("=" * 60, config.DIM)
        self.output_service.highlight("  HACKNET CLONE")
        self.output_service.append("=" * 60, config.DIM)
        self.output_service.info("'help' — команды, 'scan' — поиск машин.")
        self.output_service.info("'ls' — что есть на текущем сервере.")
        self.output_service.info("")

    def _execute_command(self):
        line = self.input_controller.commit()
        prompt = self.session.get_prompt()
        self.output_service.append(prompt + line, config.PROMPT)

        parts = line.strip().split()
        if not parts:
            return

        cmd = self.commands.get(parts[0].lower())
        if not cmd:
            self.output_service.error(f"Неизвестная команда: {parts[0]}. См. 'help'.")
            return

        cmd.execute(self.context, parts[1:])

    def _handle_autocomplete(self):
        completed, matches = self.input_controller.autocomplete(self.commands)
        if matches:
            self.output_service.info("  " + "  ".join(matches))

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.context.stop()
            return

        if event.type != pygame.KEYDOWN:
            return

        ctrl = bool(event.mod & pygame.KMOD_CTRL)

        if event.key == pygame.K_ESCAPE:
            self.context.stop()
        elif event.key == pygame.K_RETURN:
            self._execute_command()
        elif event.key == pygame.K_BACKSPACE:
            self.input_controller.backspace()
        elif event.key == pygame.K_UP:
            self.input_controller.prev_history()
        elif event.key == pygame.K_DOWN:
            self.input_controller.next_history()
        elif event.key == pygame.K_TAB:
            self._handle_autocomplete()
        elif event.key == pygame.K_l and ctrl:
            self.output_service.clear()
        elif event.unicode and event.unicode.isprintable() and not ctrl:
            self.input_controller.append(event.unicode)

    def update(self, dt):
        self.cursor_timer += dt
        if self.cursor_timer >= 500:
            self.cursor_timer = 0
            self.cursor_visible = not self.cursor_visible

        if self.session.won and not self.victory_shown:
            self.victory_shown = True
            self.output_service.info("")
            self.output_service.success("*" * 60)
            self.output_service.success("*  MISSION COMPLETE — флаг найден!")
            self.output_service.success("*" * 60)
            self.output_service.info("Введите 'exit' для выхода.")

    def render(self):
        s = self.session.current_server
        status = "cracked" if s.cracked else ("open" if s.is_open() else "locked")
        header_text = f"{s.name}  [{s.ip}]   ● {status}"
        input_line = self.session.get_prompt() + self.input_controller.text
        self.view.draw(self.buffer, header_text, input_line, self.cursor_visible)

    def run(self):
        while self.context.running:
            dt = self.clock.tick(config.FPS)
            for event in pygame.event.get():
                self.handle_event(event)
            self.update(dt)
            self.render()
        pygame.quit()