import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    def __init__(self):
        self.BOT_TOKEN = os.getenv('BOT_TOKEN')
        self.DATABASE_URL = os.getenv('DATABASE_URL')
        self._load_admin_ids()

    def _load_admin_ids(self):
        admin_ids = os.getenv('ADMIN_IDS')
        if admin_ids and admin_ids.strip():
            self.ADMIN_IDS = [int(x.strip()) for x in admin_ids.split(',')]
        else:
            self.ADMIN_IDS = []


config = Config()