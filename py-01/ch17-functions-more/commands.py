def show_help() -> None:
    print("使える命令：help, hello")


commands = {"help": show_help()}
commands["help"]()
