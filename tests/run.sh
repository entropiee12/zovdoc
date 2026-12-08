#!/bin/sh
set -eu

ZOVC=${ZOVC:-zovc}
ZOVDOC=${ZOVDOC:-build/zovdoc}
PANDOC=${PANDOC:-pandoc}
TMP=${TMPDIR:-/tmp}/zovdoc-tests-$$
trap 'rm -rf "$TMP"' 0 HUP INT TERM
mkdir -p "$TMP"

"$ZOVDOC" --compiler "$ZOVC" --root tests/fixtures --format json \
    --output "$TMP/api.json" tests/fixtures/api.zov tests/fixtures/client.zov tests/fixtures/nested/child.zov
"$ZOVDOC" --compiler "$ZOVC" --root tests/fixtures --format json \
    --output "$TMP/api-again.json" tests/fixtures/api.zov tests/fixtures/client.zov tests/fixtures/nested/child.zov
cmp "$TMP/api.json" "$TMP/api-again.json"
grep -Fq '"name": "Greeting"' "$TMP/api.json"
grep -Fq '"name": "Vec"' "$TMP/api.json"
grep -Fq '"name": "greet"' "$TMP/api.json"
grep -Fq '\t' "$TMP/api.json"
if grep -Fq 'hidden_detail' "$TMP/api.json"; then
    echo 'private symbol leaked into JSON output' >&2
    exit 1
fi

"$ZOVDOC" --compiler "$ZOVC" --root tests/fixtures --format markdown \
    --output "$TMP/api.md" tests/fixtures/api.zov tests/fixtures/client.zov tests/fixtures/nested/child.zov
grep -Fq 'Calls [greet](#api-api-greet)' "$TMP/api.md"
grep -Fq '```zov' "$TMP/api.md"
grep -Fq '### `Vec` {#api-api-Vec}' "$TMP/api.md"
grep -Fq '[`nested::child`](#api-nested-child-module)' "$TMP/api.md"
grep -Fq '## Module `nested::child` {#api-nested-child-module}' "$TMP/api.md"
grep -Fq '## Module `client`' "$TMP/api.md"
grep -Fq 'cross-module call to [greet](#api-api-greet)' "$TMP/api.md"
if grep -Fq 'hidden_detail' "$TMP/api.md"; then
    echo 'private symbol leaked into Markdown output' >&2
    exit 1
fi

if "$ZOVDOC" --compiler "$ZOVC" --root tests/fixtures --format json \
    --output "$TMP/invalid.json" tests/fixtures/invalid.zov; then
    echo 'invalid Zov source was accepted' >&2
    exit 1
fi
if "$ZOVDOC" --compiler "$ZOVC" --root tests/fixtures --format markdown \
    --output "$TMP/private-link.md" tests/fixtures/private_link.zov; then
    echo 'link to private symbol was accepted' >&2
    exit 1
fi

if "$ZOVDOC" --compiler "$ZOVC" --pandoc zovdoc-missing-pandoc \
    --root tests/fixtures --format html --output "$TMP/missing.html" \
    tests/fixtures/api.zov; then
    echo 'missing Pandoc executable was accepted' >&2
    exit 1
fi

if command -v "$PANDOC" >/dev/null 2>&1; then
    "$ZOVDOC" --compiler "$ZOVC" --pandoc "$PANDOC" --root tests/fixtures \
        --format html --output "$TMP/api.html" tests/fixtures/api.zov tests/fixtures/client.zov tests/fixtures/nested/child.zov
    grep -Fq '<html' "$TMP/api.html"
fi

echo 'zovdoc tests passed'
