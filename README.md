# zovdoc

`zovdoc` is the first-party API documentation generator for Zov. It reads Zov source through the compiler's syntax view v4 interface, extracts public declarations with attached `///` documentation, and produces deterministic JSON, Markdown, or Pandoc-rendered HTML.

## Build

Use a `zovc` that supports syntax view v4:

```sh
make ZOVC=/path/to/zovc
```

This writes `build/zovdoc`. The compiler is a build-time dependency; generated documentation does not require `zovc` after it has been produced.

## Generate documentation

Pass source files explicitly. `--root` removes the source-root prefix from module names and reported paths.

```sh
build/zovdoc --compiler /path/to/zovc --root src \
  --format html --output api.html src/net.zov src/parse.zov
```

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

## License

GPL-3.0-only. See [LICENSE](LICENSE).
