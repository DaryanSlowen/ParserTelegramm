import sys
import logging
from datetime import datetime
from typing import Optional

class ColorLogger:

    COLORS = {
        'RESET': '\033[0m',
        'BLACK': '\033[30m',
        'RED': '\033[31m',
        'GREEN': '\033[32m',
        'YELLOW': '\033[33m',
        'BLUE': '\033[34m',
        'MAGENTA': '\033[35m',
        'CYAN': '\033[36m',
        'WHITE': '\033[37m',
        'BRIGHT_BLACK': '\033[90m',
        'BRIGHT_RED': '\033[91m',
        'BRIGHT_GREEN': '\033[92m',
        'BRIGHT_YELLOW': '\033[93m',
        'BRIGHT_BLUE': '\033[94m',
        'BRIGHT_MAGENTA': '\033[95m',
        'BRIGHT_CYAN': '\033[96m',
        'BRIGHT_WHITE': '\033[97m',
        'BOLD': '\033[1m',
        'DIM': '\033[2m',
        'ITALIC': '\033[3m',
        'UNDERLINE': '\033[4m',
    }

    LEVELS = {
        'SUCCESS': {'color': 'BRIGHT_GREEN', 'symbol': '+', 'text': 'SUCCESS'},
        'INFO': {'color': 'BRIGHT_CYAN', 'symbol': 'i', 'text': 'INFO'},
        'WARNING': {'color': 'BRIGHT_YELLOW', 'symbol': '!', 'text': 'WARN'},
        'ERROR': {'color': 'BRIGHT_RED', 'symbol': 'X', 'text': 'ERROR'},
        'DEBUG': {'color': 'BRIGHT_MAGENTA', 'symbol': '*', 'text': 'DEBUG'},
        'SYSTEM': {'color': 'BRIGHT_BLUE', 'symbol': '>', 'text': 'SYSTEM'},
    }

    def __init__(self, show_timestamp: bool = True):
        self.show_timestamp = show_timestamp
        if sys.platform == 'win32':
            import os
            os.system('color')

    def _get_timestamp(self) -> str:
        if self.show_timestamp:
            return datetime.now().strftime("%H:%M:%S")
        return ""

    def _format_message(self, level: str, message: str, prefix: Optional[str] = None) -> str:
        level_config = self.LEVELS.get(level, self.LEVELS['INFO'])
        color = self.COLORS[level_config['color']]
        reset = self.COLORS['RESET']
        dim = self.COLORS['DIM']
        bold = self.COLORS['BOLD']

        parts = []

        if self.show_timestamp:
            timestamp = self._get_timestamp()
            parts.append(f"{dim}[{timestamp}]{reset}")

        level_text = level_config['text']
        parts.append(f"{color}{bold}[{level_text}]{reset}")

        if prefix:
            parts.append(f"{self.COLORS['BRIGHT_MAGENTA']}[{prefix}]{reset}")

        parts.append(message)

        return " ".join(parts)

    def success(self, message: str, prefix: Optional[str] = None):
        print(self._format_message('SUCCESS', message, prefix))

    def info(self, message: str, prefix: Optional[str] = None):
        print(self._format_message('INFO', message, prefix))

    def warning(self, message: str, prefix: Optional[str] = None):
        print(self._format_message('WARNING', message, prefix))

    def error(self, message: str, prefix: Optional[str] = None):
        print(self._format_message('ERROR', message, prefix))

    def debug(self, message: str, prefix: Optional[str] = None):
        print(self._format_message('DEBUG', message, prefix))

    def system(self, message: str, prefix: Optional[str] = None):
        print(self._format_message('SYSTEM', message, prefix))

    def banner(self):
        banner_text = f"""
{self.COLORS['BRIGHT_CYAN']}===============================================================
{self.COLORS['BRIGHT_WHITE']}
  _______   ______   _        ______    ____   _____            __  __
 |__   __| |  ____| | |      |  ____|  / ___| |  __ \\     /\\   |  \\/  |
    | |    | |__    | |      | |__    | |  _  | |__) |   /  \\  | \\  / |
    | |    |  __|   | |      |  __|   | | | | |  _  /   / /\\ \\ | |\\/| |
    | |    | |____  | |____  | |____  | |_| | | | \\ \\  / ____ \\| |  | |
    |_|    |______| |______| |______|  \\____| |_|  \\_\\/_/    \\_\\_|  |_|

{self.COLORS['BRIGHT_YELLOW']}            [ Parser Bot v1.0 Professional ]
{self.COLORS['BRIGHT_CYAN']}
===============================================================
{self.COLORS['BRIGHT_GREEN']}  Developer:  {self.COLORS['BRIGHT_WHITE']}@DaryanSlowen
{self.COLORS['BRIGHT_GREEN']}  Version:    {self.COLORS['BRIGHT_WHITE']}1.0.0
{self.COLORS['BRIGHT_GREEN']}  License:    {self.COLORS['DIM']}MIT License
{self.COLORS['BRIGHT_CYAN']}==============================================================={self.COLORS['RESET']}
        """
        print(banner_text)

    def divider(self, char: str = "-", length: int = 60, color: str = 'DIM'):
        color_code = self.COLORS.get(color, self.COLORS['DIM'])
        reset = self.COLORS['RESET']
        print(f"{color_code}{char * length}{reset}")

logger = ColorLogger(show_timestamp=True)


class ColoredLogHandler(logging.Handler):

    def __init__(self, color_logger: ColorLogger):
        super().__init__()
        self.color_logger = color_logger

    def emit(self, record):
        try:
            msg = self.format(record)

            if "Start polling" in msg or "Run polling for bot" in msg:
                return

            if record.levelno >= logging.ERROR:
                if "TelegramConflictError" in msg:
                    if "terminated by other getUpdates" in msg:
                        self.color_logger.warning("Another bot instance detected, waiting...", "TELEGRAM")
                else:
                    self.color_logger.error(msg, "TELEGRAM")
            elif record.levelno >= logging.WARNING:
                if "Sleep for" in msg and "seconds and try again" in msg:
                    return
                self.color_logger.warning(msg, "TELEGRAM")
            elif record.levelno >= logging.INFO:
                if "Updates were skipped" in msg:
                    self.color_logger.info("Reconnected to Telegram", "TELEGRAM")
                elif "Polling started" in msg:
                    self.color_logger.success("Polling started successfully", "TELEGRAM")
            else:
                self.color_logger.debug(msg, "TELEGRAM")
        except Exception:
            self.handleError(record)


def setup_logging():
    handler = ColoredLogHandler(logger)
    handler.setFormatter(logging.Formatter('%(message)s'))

    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(logging.WARNING)

    logging.getLogger('aiogram').setLevel(logging.WARNING)
    logging.getLogger('aiohttp').setLevel(logging.ERROR)
    logging.getLogger('asyncio').setLevel(logging.ERROR)