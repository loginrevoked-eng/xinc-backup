from colorama import Fore, Style, init

init()

def panic(message: str, code: int = 1):
    print(f"{Fore.RED}FATAL{Style.RESET_ALL}: {message}")
    exit(code)



