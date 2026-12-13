#!/bin/sh
# Regenerate the site's screenshots from zynthian-ui's theme playground, offscreen.
#
# The playground (desktop/theme_playground.sh in zynthian-ui) draws the Qt UI's real theme QML
# with fake models: no zynthian, JACK or audio behind it, and no personal data in the pictures.
# Its daw bar is a stand-in (a plain strip of the bar's height), cut off here; pictures of the
# real bottom bar are curated QEMU VM screenshots (docs/assets/screens/vm/, tools/vm-shots.txt),
# not made by this script.
#
# Usage: tools/screenshots.sh [ZYNTHIAN_UI_CHECKOUT]
#   default checkout: $ZYNTHIAN_UI or ../zynthian-ui next to this repository.
# Needs: the checkout's playground deps (python3 with PySide6, or uv), ImageMagick (magick).
set -eu

here=$(cd "$(dirname "$0")/.." && pwd)
ui=${1:-${ZYNTHIAN_UI:-$here/../zynthian-ui}}
ui=$(cd "$ui" && pwd)
out=$here/docs/assets/screens
pg=$ui/desktop/theme_playground.sh
[ -x "$pg" ] || { echo "screenshots.sh: no $pg (give the zynthian-ui checkout)" >&2; exit 2; }
command -v magick >/dev/null || { echo "screenshots.sh: needs ImageMagick (magick)" >&2; exit 2; }
mkdir -p "$out"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

# shot NAME PLAYGROUND-ARGS...: preset 3 = 1920x1200 @1.5 (the Duet), a 1280x800 logical stage.
# In the daw layout the playground's bar stand-in (the bar's height: 800 / 12 = 67 px) is cut off.
shot() {
	name=$1; shift
	# audio chains only: MIDI-only chains have no mixer strip header / fader yet
	QT_QPA_PLATFORM=offscreen "$pg" --no-reload --preset 3 --set midiOnly=0 "$@" --shot "$tmp/$name.png" >/dev/null
	chop=
	case " $* " in *" --layout daw "*) chop="-gravity South -chop 0x67" ;; esac
	# 256 colours, no dither (flat UI colours), metadata stripped: keeps the repository small
	# shellcheck disable=SC2086
	magick "$tmp/$name.png" $chop -strip +dither -colors 256 -define png:compression-level=9 "PNG8:$out/$name.png"
	echo "$out/$name.png $(du -k "$out/$name.png" | cut -f1) KB"
}

for theme in enterprise tk slate; do
	shot "$theme-mixer-daw" --theme "$theme" --layout daw --screen mixer
	shot "$theme-launcher-daw" --theme "$theme" --layout daw --screen launcher
	shot "$theme-chain-pane" --theme "$theme" --layout daw --screen chain_control \
		--set controlLayout='"grid"' --set ccPane=true
	shot "$theme-chain-options-pane" --theme "$theme" --layout daw --screen chain_control \
		--set controlLayout='"grid"' --set ccPane=true --prop 'fakeCc.openedScreen="chain_options"'
done
# the Grid layout over the whole width (chain pane hidden) and the keypad layout for comparison
shot enterprise-grid --theme enterprise --layout daw --screen chain_control \
	--set controlLayout='"grid"' --set ccPane=false
shot tk-mixer-keypad --theme tk --layout keypad --screen mixer
shot enterprise-arranger-daw --theme enterprise --layout daw --screen arranger

echo "zynthian-ui: $(git -C "$ui" log -1 --format='%h %cs' 2>/dev/null || echo '?')"
