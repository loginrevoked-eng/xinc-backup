import os
import asyncio
from telegram import Bot
from telegram.error import NetworkError
from typing import Protocol
from compressions import CompressionType, Compressions
from ui import panic




def host() -> str:
    return "{}@{}".format(os.environ["USERNAME"], os.environ["COMPUTERNAME"])

class BackupManger(Protocol):
    def backup(self, filepath:str) -> None:
        ...

class TelegramBackupManager:
    def __init__(self, token: str, chatid: int):
        self.token = token
        self.chatid = chatid
        self.bot = Bot(token=token)
        self.iscompressed = False

    async def _backup(self, filepath: str):
        try:
            with open(filepath, "rb") as f:
                await self.bot.send_document(chat_id=self.chatid, document=f, caption=f"from {host()}")
                print(f"File {filepath}{' (compressed)' if self.iscompressed else ''} was uploaded to {self.chatid} successfully")
        except NetworkError:
            panic("Telegram upload failed because the bot could not connect")

    def backup(self, filepath: str):
        asyncio.run(self._backup(filepath))

    def backup_sync(self, filepath: str):
        self.backup(filepath)

class GenericBackupManger:
    def __init__(
        self, 
        filepath:str, 
        manager:BackupManger, 
        compression_type:CompressionType=CompressionType.ZIP, 
        max_size:int=20*1024*1024
    ):
        self.filepath = filepath
        self.manager = manager
        self.compression_type = compression_type
        self.max_size = max_size

    def filter(self) -> bool:
        return (
            os.path.exists(self.filepath)
            and
            os.path.getsize(self.filepath) <= self.max_size
        )

    def prepare(self):
        if os.path.isdir(self.filepath):
            self.compress_file()
            self.manager.iscompressed = True

    def compress_file(self):
        match self.compression_type:
            case CompressionType.ZIP:
                self.filepath = Compressions.zip(self.filepath)
            case CompressionType.TAR:
                self.filepath = Compressions.tar(self.filepath)
            case CompressionType.GZIP:
                self.filepath = Compressions.gzip(self.filepath)

    def backup(self):
        if not os.path.exists(self.filepath):
            panic("File does not exist")
        self.prepare()
        if not self.filter():
            panic("File does not exist or is too large")
        self.manager.backup(self.filepath)


if __name__ == "__main__":
    backup_manager = GenericBackupManger(
        "test.txt", 
        TelegramBackupManager("TOKEN", "CHATID")
    )
    backup_manager.backup()
