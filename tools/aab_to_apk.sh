#!/usr/bin/env bash
# CI가 만든 unsigned AAB를 universal APK로 바꾸면서 릴리스 키로 서명한다.
# (GitHub Actions 워크플로는 그대로 두고, AAB만 받아 로컬에서 마무리하는 방식)
#
#   tools/aab_to_apk.sh app-release.aab builds/oneulmwobwa-1.2.0.apk
#
# 필요한 것: JDK 17(java), bundletool jar, $HOME/.keystore 키와 pass.txt
set -euo pipefail

AAB="${1:?unsigned AAB 경로를 넣어 주세요}"
APK_OUT="${2:-builds/oneulmwobwa-release.apk}"

BUNDLETOOL="${BUNDLETOOL:-$HOME/.local/bundletool.jar}"
KEYSTORE="${KEYSTORE:-$HOME/.keystore/oneulmwobwa-release.jks}"
PASSFILE="${PASSFILE:-$HOME/.keystore/pass.txt}"
ALIAS="${KEY_ALIAS:-oneulmwobwa}"
APKS="${APK_OUT}.apks"

for f in "$AAB" "$BUNDLETOOL" "$KEYSTORE" "$PASSFILE"; do
  [ -e "$f" ] || { echo "없음: $f" >&2; exit 1; }
done
command -v java >/dev/null 2>&1 || { echo "java가 없습니다. JDK 17을 PATH에 넣으세요." >&2; exit 1; }

mkdir -p "$(dirname "$APK_OUT")"
java -jar "$BUNDLETOOL" build-apks \
  --bundle="$AAB" --output="$APKS" --mode=universal \
  --ks="$KEYSTORE" --ks-key-alias="$ALIAS" \
  --ks-pass="file:$PASSFILE" --key-pass="file:$PASSFILE"

python3 - "$APKS" "$APK_OUT" <<'PY'
import sys, zipfile
apks, out = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(apks) as z, open(out, "wb") as f:
    f.write(z.read("universal.apk"))
print("universal APK:", out)
PY
rm -f "$APKS"

APKSIGNER="${APKSIGNER:-$HOME/.local/android-14/apksigner}"
if [ -x "$APKSIGNER" ]; then
  "$APKSIGNER" verify --print-certs "$APK_OUT"
fi
