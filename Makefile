# world.execute(me); - the MV pipeline
#
#   make help      list the targets
#   make prepare   decode the source audio and run the analysis stage (once)
#   make build     regenerate every generated file from the source material
#   make check     lint + the seven-category quality gate
#   make test      the maths state-machine unit test
#   make render    render the film on the GPU (about 5 minutes)
#   make mux       mux the render with the master audio into output.mp4
#   make verify    verify the delivered file
#   make all       build -> check -> test -> render -> mux -> verify

ROOT := $(CURDIR)
HF   := npx --yes hyperframes@latest

export npm_config_cache := "$(ROOT)/.npm-cache"
export HOME := "$(ROOT)/work/home"
export FFMPEG_ENCODE_TIMEOUT_MS := 2400000

$(shell mkdir -p "$(ROOT)/work/home" "$(ROOT)/.npm-cache")

.PHONY: help deps prepare build check test render mux verify all clean

help:
	@grep -E '^#   ' $(MAKEFILE_LIST) | sed 's/^#   //'

deps:
	python3 -m pip install -r requirements.txt

prepare:
	bash work/prepare.sh

build:
	bash work/rebuild_all.sh

check:
	bash work/hf.sh
	bash work/check_only.sh

test:
	node work/test_mathstate.js

render:
	bash work/final_render.sh

mux:
	bash work/finish.sh

verify:
	bash work/verify_all.sh
	python3 work/audit_cjk.py

all: prepare build check test render mux verify

clean:
	rm -rf render work/_snapshot work/snapcmp
	rm -f work/audio_mono.wav work/out_audio.wav work/_out_audio.wav work/*.png work/check*.json work/check*.err
