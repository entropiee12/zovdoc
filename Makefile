ZOVC ?= zovc

.PHONY: all test clean

all: build/zovdoc

build/zovdoc: src/main.zov
	mkdir -p build
	$(ZOVC) src/main.zov -o $@

test: build/zovdoc
	ZOVC='$(ZOVC)' ZOVDOC=build/zovdoc sh tests/run.sh

clean:
	rm -f build/zovdoc
