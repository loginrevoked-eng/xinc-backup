from io import TextIOWrapper
import sys
import toml
import os
from cryptomanager import CryptoManager
from configmanager import ConfigManger
from ui import panic
from dotfiles import MAGIC, secure_open


class CredentialManager:
    def __init__(self, credential_dotfile: str = None, key:bytes=None):
        self.credential_dotfile = credential_dotfile or ConfigManger().get("creds_filepath")
        self.creds = None
        self.key = key or CryptoManager.get_key()

        self.load()

    def is_set(self, credential_id:str) -> bool:
        return credential_id in self.creds

    def exists(self):
        return os.path.exists(self.credential_dotfile)

    def create(self):
        self.creds = {}
        self.sync()

    def sync(self):
        dir_name = os.path.dirname(self.credential_dotfile) or "."
        os.makedirs(dir_name, exist_ok=True)
        with secure_open(self.credential_dotfile, "w", key=self.key) as file:
            file.write(toml.dumps(self.creds))

    def load(self):
        if not self.exists() or os.path.getsize(self.credential_dotfile) == 0:
            self.creds = {}
            return

        with open(self.credential_dotfile, "rb") as file:
            raw = file.read()

        if raw.startswith(MAGIC):
            with secure_open(self.credential_dotfile, "r", key=self.key) as file:
                data = file.read()
        else:
            data = raw.decode("utf-8")

        self.creds = toml.loads(data) if data.strip() else {}

    def change(self, credential_id: str, credential_value: str):
        if self.creds is None: panic("called store before loading credentials")
        elif credential_id not in self.creds: panic(f"credential {credential_id} does not exist thus can not be changed")
        else:
            self.creds[credential_id] = credential_value
            self.sync()

    def add(self, credential_id: str, credential_value: str):
        if self.creds is None: panic("called store before loading credentials")
        elif credential_id in self.creds: panic(f"credential {credential_id} already exists")
        else:
            self.creds[credential_id] = credential_value
            self.sync()

    def remove(self, credential_id: str):
        if self.creds is None: panic("called store before loading credentials")
        elif credential_id not in self.creds: panic(f"credential {credential_id} does not exist")
        else:
            del self.creds[credential_id]
            self.sync()

    def grab(self, credential_id: str) -> str:
        if self.creds is None: panic("called store before loading credentials")
        elif credential_id not in self.creds: panic(f"credential {credential_id} does not exist")
        else: return self.creds[credential_id]

    def dump(self, censored: bool = False, f: TextIOWrapper = sys.stdout):
        if self.creds is None:
            panic("called dump before loading credentials")
            return
        if censored:
            f.write("Censored credentials:\n")
            for key, value in self.creds.items():
                f.write(f"{key}: {'*' * len(str(value))}\n")
        else:
            f.write("All credentials:\n")
            for key, value in self.creds.items():
                f.write(f"{key}: {value}\n")

    def clearall(self):
        for key, _ in self.creds.items():
            self.creds[key] = type(self.creds[key])()
        self.sync()



if __name__ == "__main__":
    cm = CredentialManager("credentials.toml")
    if not cm.exists():
        cm.create()
    cm.load()
    if not cm.is_set("api_key"):
        cm.add("api_key", "added_value")
    if not cm.is_set("api_secret"):
        cm.add("api_secret", "added_value")
    cm.dump(censored=False)
    cm.change("api_key", "changed_value")
    cm.remove("api_key")
    cm.sync()
    cm.dump(censored=False)
    print(cm.grab("api_secret"))
