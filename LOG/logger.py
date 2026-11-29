import logging

class LogGenerator:
    @staticmethod
    def log_generator():
        logging.basicConfig(
            filename="app.log",
            level=logging.INFO,
            format="%(asctime)s - %(levelname)s - %(message)s"
        )
        return logging.getLogger()