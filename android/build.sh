#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PATH="${BUILD_TOOLS:-${ANDROID_HOME:-}/build-tools/35.0.0}:$PATH"
jarfile=${ANDROID_JAR:-${ANDROID_HOME:-}/platforms/android-35/android.jar}
base=3aab34d71f197c530fa96cd0fc2469672547929d
umask 077
out=$(mktemp -d)
trap 'python3 -c "import shutil,sys; shutil.rmtree(sys.argv[1])" "$out"' EXIT
mkdir "$out/assets" "$out/classes"
git -C .. archive "$base" index.html manifest.webmanifest icon.svg wallpapers | tar -xC "$out/assets"
# Assets ship inside the APK. Avoid registering a service worker or offering
# browser-only downloads that the embedded view cannot complete.
python3 - "$out/assets/index.html" <<'PY'
from pathlib import Path
import sys
p = Path(sys.argv[1])
s = p.read_text()
assert s.count("if('serviceWorker'in navigator") == 1
s = ''.join(line for line in s.splitlines(True) if not line.startswith("if('serviceWorker'in navigator"))
assert s.count("card.append(art,title,note,link)") == 1
s = s.replace("card.append(art,title,note,link)", "card.append(art,title,note)")
p.write_text(s)
PY
aapt2 compile --dir res -o "$out/res.zip"
aapt2 link -o "$out/app.apk" -I "$jarfile" --manifest AndroidManifest.xml -A "$out/assets" "$out/res.zip"
javac -encoding UTF-8 -source 8 -target 8 -bootclasspath "$jarfile:$(dirname "$(command -v d8)")/core-lambda-stubs.jar" -d "$out/classes" MainActivity.java
d8 --min-api 26 --lib "$jarfile" --output "$out" "$out"/classes/cell/mieson656/afterhours/*.class
zip -jq "$out/app.apk" "$out/classes.dex"
zipalign -f 4 "$out/app.apk" "$out/aligned.apk"
# One-time test certificate, never distributed or committed.
keytool -genkeypair -keystore "$out/test.p12" -alias test -keyalg RSA -keysize 3072 \
    -validity 3650 -dname "CN=AFTERHOURS Test" -storepass android -keypass android
apksigner sign --ks "$out/test.p12" --ks-pass pass:android --v4-signing-enabled false \
    --out "$out/AFTERHOURS.apk" "$out/aligned.apk"
apk="$out/AFTERHOURS.apk"
apksigner verify --verbose --print-certs "$apk"
zipalign -c 4 "$apk"
aapt dump badging "$apk"
aapt dump permissions "$apk" > "$out/permissions"
if grep -q uses-permission "$out/permissions"; then exit 1; fi
dexdump "$out/classes.dex" > "$out/dump"
grep -q 'Lcell/mieson656/afterhours/MainActivity;' "$out/dump"
test "$(wc -c < "$apk")" -lt 5242880
cp "$apk" AFTERHOURS.apk
sha256sum AFTERHOURS.apk
