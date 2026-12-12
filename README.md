<p align="center">
  <a href="https://zov-lang.pages.dev/about/brand/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://zov-lang.pages.dev/assets/zovi/white-transparent/zovi-white-transparent-64.png">
      <img src="https://zov-lang.pages.dev/assets/zovi/black-transparent/zovi-black-transparent-64.png" alt="Zovi, the Zov mascot" width="48" />
    </picture>
  </a>
</p>

# zovdoc

`zovdoc` is the first-party API documentation generator for Zov. It reads Zov source through the compiler's syntax view v4 interface, extracts public declarations with attached `///` documentation, and produces deterministic JSON, Markdown, or Pandoc-rendered HTML.

## Build

Use a `zovc` that supports syntax view v4:

```sh
make ZOVC=/path/to/zovc
```

This writes `build/zovdoc`. The compiler is a build-time dependency; generated documentation does not require `zovc` after it has been produced.

## Install and upgrade

Build and install zovdoc from a checked-out source tree with the Zov package
manager:

```sh
zov pkg install .
```

The command installs `zovdoc` under `~/.local/bin` by default. Pass
`--prefix DIR` to use a different prefix, and make sure its `bin` directory is
on `PATH`. To upgrade, switch this checkout to the revision you want and run
the same install command again; the installer replaces the existing binary
only after the new build succeeds.

## Generate documentation

Pass source files explicitly. `--root` removes the source-root prefix from module names and reported paths. After installation, use the `zov doc` command; it forwards options to the installed `zovdoc` tool.

```sh
zov doc --compiler /path/to/zovc --root src \
  --format html --output api.html src/net.zov src/parse.zov
```

The standalone `zovdoc` executable accepts the same options.

Pass the project's manifest to use its `[package].name` as the current
package namespace. Map each dependency source root to its manifest package
name, and pass all mapped source files to the same invocation:

```sh
zov doc --manifest zov.toml --root src \
  --package-root codec=.zov/deps/codec/src \
  --format markdown --output api.md \
  src/*.zov .zov/deps/codec/src/*.zov
```

Module IDs become package-qualified, such as `app::api` and `codec::parse`.
Use a fully qualified target in a cross-package comment link, for example
`{@link codec::parse::Parser}`. A short link such as `{@link util::helper}`
resolves within the package of the declaration containing that comment.

Formats:

- `json`: stable schema version 1 containing public symbols, signatures, source paths, and documentation text.
- `markdown`: module navigation, declaration anchors, signatures, and resolved API references.
- `html`: the Markdown output rendered by Pandoc. Pandoc is required only for this format.

Use `{@link module::symbol}` in `///` comments to link to another public API item. References to missing or private symbols fail generation with a diagnostic. Fenced code examples are copied to the output without interpreting link syntax inside them.

Run `build/zovdoc --help` for all options. `--template` and `--css` are passed to Pandoc in HTML mode.

## Development

```sh
make ZOVC=/path/to/zovc test
```

The test script checks deterministic JSON, public/private filtering, Markdown links and examples, invalid source, private-link failures, and HTML when Pandoc is installed.

## Optional Codex support

Codex agent roles and skills are optional and do not replace this repository's normal build or review process. See the [ZOV Codex setup guide](https://github.com/entropiee12/zov/blob/master/docs/codex/README.md)
for setup and usage.

## License

GPL-3.0-only. See [LICENSE](LICENSE).
