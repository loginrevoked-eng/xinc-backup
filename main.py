import asyncio
import argparse
from typing import Dict
from enum import IntEnum, auto
from dataclasses import dataclass
from backupmanagers import GenericBackupManger, TelegramBackupManager
from compressions import CompressionType
from configmanager import ConfigManger
from credentials import CredentialManager
from policies import PoliciesManager
from quickauth import TheBot
from ui import panic


class Cli:
    def __init__(self, prog: str, description: str):
        self.prog = prog
        self.description = description

    def parse_args(self):
        parser = argparse.ArgumentParser(prog=self.prog, description=self.description)
        parser.add_argument("--register", "-r", help="Get the chat id dynamically")
        parser.add_argument("--file", "-f", help="Path to the file to backup")
        parser.add_argument("--backup-options", "-bo", help="Backup options", choices=["telegram"], default="telegram")
        parser.add_argument("--compression-options", "-co", help="Compression options", choices=["zip", "tar", "gzip"], default="zip")

        subcommands = parser.add_subparsers(dest="subcommands")
        policies = subcommands.add_parser("policies")
        creds = subcommands.add_parser("credentials")
        config = subcommands.add_parser("config")

        policies.add_argument("--disable", "-d", help="Disable a policy", type=str)
        policies.add_argument("--enable", "-e", help="Enable a policy", type=str)
        policies.add_argument("--toggle", "-t", help="Toggle a policy", type=str)
        policies.add_argument("--where", "-l", help="List all policies", action="store_true")
        policies.add_argument("--dump", "-dp", help="Dump a policy", type=str, nargs="?", const="all")

        creds.add_argument("--new-token", "-nt", help="Create a new token", type=str)
        creds.add_argument("--new-chatid", "-nc", help="Create a new chat ID", type=int)
        creds.add_argument("--clear-all", "-ca", help="Clear all credentials", action="store_true")
        creds.add_argument("--dump-uncensored", "-du", help="Dump uncensored credentials", action="store_true")

        config.add_argument("--default-manager", "-dm", help="Set default Backup manager", type=str, choices=["telegram"])
        config.add_argument("--creds-file", "-cf", help="Set credentials file path", type=str)
        config.add_argument("--policies-regkey", "-pr", help="Set policies registry key", type=str)
        config.add_argument("--dump", "-d", help="Dump configuration", action="store_true")
        
        return parser.parse_args()

    def dispatch(self):
        args = self.parse_args()
        match args.subcommands:
            case x if x is None:
                self.main(args)
            case "policies":
                self.policies(args)
            case "credentials":
                self.credentials(args)
            case "config":
                self.config(args)
    def main(self, args):
        if args.register:
            asyncio.run(TheBot().run())
            return
        match args.backup_options:
            case "telegram":
                self.telegram_backup(args)
            case _:
                panic("unimplemented backup option")
    def telegram_backup(self, args):
        if args.file is None:
            panic("file path is required for telegram backup")
        config = ConfigManger()
        credentials = CredentialManager(config.get("creds_filepath"))
        if not credentials.is_set("telegram_token") or not credentials.is_set("telegram_chatid"):
            panic("Missing telegram credentials. Run `python main.py --register` or set them with `python main.py credentials --new-token ...` and `--new-chatid ...`.")
        manager = GenericBackupManger(
            filepath=args.file,
            manager=TelegramBackupManager(
                token=credentials.grab("telegram_token"),
                chatid=credentials.grab("telegram_chatid")
            ),
            compression_type=CompressionType(args.compression_options),
        )
        manager.backup()

    def policies(self, args):
        policies = PoliciesManager()
        did_action = False
        if args.dump is not None:
            did_action = True
            if policies.exists():
                policies.load()
            if args.dump == "all":
                policies.dump()
            else:
                if not hasattr(policies.policies, args.dump):
                    panic(f"Policy {args.dump} not found")
                print(f"{args.dump}: {'enabled' if getattr(policies.policies, args.dump) else 'disabled'}")
        if args.toggle is not None:
            did_action = True
            if not policies.exists():
                policies.create()
            policies.load()
            policies.toggle(args.toggle)
        if args.enable is not None:
            did_action = True
            if not policies.exists():
                policies.create()
            policies.load()
            policies.enable(args.enable)
        if args.disable is not None:
            did_action = True
            if not policies.exists():
                policies.create()
            policies.load()
            policies.disable(args.disable)
        if args.where:
            did_action = True
            print(f"Policies are stored in {policies.where()}")
        if not did_action:
            panic("No action specified")
        
        
    
    def credentials(self, args):
        creds = CredentialManager()
        if args.new_token is not None:
            if creds.is_set("telegram_token"):
                creds.change("telegram_token", args.new_token)
            else:
                creds.add("telegram_token", args.new_token)
        elif args.new_chatid is not None:
            if creds.is_set("telegram_chatid"):
                creds.change("telegram_chatid", args.new_chatid)
            else:
                creds.add("telegram_chatid", args.new_chatid)
        elif args.dump_uncensored:
            creds.dump()
        elif args.clear_all:
            creds.clearall()
        else:
            panic("No action specified")

    def config(self, args):
        config = ConfigManger()
        if args.default_manager:
            config.set("default_manager", args.default_manager)
        if args.creds_file:
            config.set("creds_filepath", args.creds_file)
        if args.policies_regkey:
            config.set("policies_regkey", args.policies_regkey)
        if args.dump:
            config.dump_pretty()
        if not (args.default_manager or args.creds_file or args.policies_regkey or args.dump):
            panic("No action specified")


if __name__ == "__main__":
    cli = Cli("errydium", "Data backup tool")
    cli.dispatch()
