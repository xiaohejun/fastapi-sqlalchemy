import logging

class ColorFormatter(logging.Formatter):
    COLORS = {
        'DEBUG': '\033[36m',    # 青色
        'INFO': '\033[32m',     # 绿色
        'WARNING': '\033[33m',  # 黄色
        'ERROR': '\033[31m',    # 红色
        'CRITICAL': '\033[41m', # 红底
    }
    RESET = '\033[0m'

    def format(self, record):
        color = self.COLORS.get(record.levelname, self.RESET)
        # 只保留 name 后 10 个字符
        record.name = record.name[-10:]
        record.levelname = f"{color}{record.levelname:<8}{self.RESET}"
        return super().format(record)

class LoggerProvider:
    @staticmethod
    def get_logger(name: str = "default") -> logging.Logger:
        handler = logging.StreamHandler()
        # 优化日志格式，添加时间显示，name右对齐10位
        fmt = '%(asctime)s | %(levelname)s | %(name)10s | %(message)s'
        datefmt = '%Y-%m-%d %H:%M:%S'
        handler.setFormatter(ColorFormatter(fmt, datefmt=datefmt))
        logger = logging.getLogger(name)
        logger.setLevel(logging.INFO)
        if not logger.hasHandlers():
            logger.addHandler(handler)
        return logger