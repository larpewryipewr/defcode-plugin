"""Minimal example plugin for DefCode API v1."""


def register(api):
    def hello(args):
        suffix = " ".join(args).strip()
        if suffix:
            print(f"Hello, {suffix}!")
        else:
            print("Hello from DefCode Plugins!")

    api.register_command(
        "hello",
        hello,
        description="Print a greeting. Usage: :hello [name]",
    )
    api.add_system_prompt("A local hello example plugin is installed.")
