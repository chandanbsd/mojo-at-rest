# 0003 The toolchain check is a hello program in toolchain/
status: approved
code: toolchain/hello.mojo, pixi.toml

Assumed: a program that prints one line lives at `toolchain/hello.mojo` and runs with `pixi run hello`.
Alternative: another folder or command name.
Why: it keeps the check apart from where framework code will go, which is not decided yet.
