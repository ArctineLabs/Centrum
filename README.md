![Centrum icon](assets/icons/centrum.svg)
# Centrum
[ArctineOS](https://arctine.rootsource.cc/OS)' System management (and update) app

It facilitates the usage of the operating system by letting you manage tools (that are mostly/normally handled in a terminal) over a GUI instead.

## Utensils
Utensils is the bash backend for some operations involving bootc, dconf and/or other tools that cannot be used in the Python code directly.

It can be invoked manually, but shouldn't.

## Development
The shell.nix includes practically all you need, if you use nix. From the root of the repository, simply run `nix-shell`.

For other distros, I will finish writing the README after release.
