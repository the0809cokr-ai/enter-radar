#!/usr/bin/env bash
# CI가 뽑은 unsigned release APK를 릴리스 키로 서명해 builds/에 넣는다.
#
#   tools/sign_release.sh app-release-unsigned.apk builds/oneulmwobwa-1.2.0.apk
#
# 필요한 것: JDK(apksigner용), Android build-tools(zipalign·apksigner),
#            $HOME/.keystore/oneulmwobwa-release.jks + pass.txt
set -euo pipefail

APK_IN="${1:?unsigned APK 경로를 넣어 주세요}"
APK_OUT="${2:-builds/oneulmwobwa-release.apk}"

KEYSTORE="${KEYSTORE:-$HOME/.keystore/oneulmwobwa-release.jks}"
PASSFILE="${PASSFILE:-$HOME/.keystore/pass.txt}"
ALIAS="${KEY_ALIAS:-oneulmwobwa}"
BUILD_TOOLS="${BUILD_TOOLS:-$HOME/.local/android-14}"
ZIPALIGN="$BUILD_TOOLS/zipalign"
APKSIGNER="$BUILD_TOOLS/apksigner"

for f in "$APK_IN" "$KEYSTORE" "$PASSFILE" "$ZIPALIGN" "$APKSIGNER"; do
  [ -e "$f" ] || { echo "없음: $f" >&2; exit 1; }
done

mkdir -p "$(dirname "$APK_OUT")"
TMP="${APK_OUT}.aligned"
"$ZIPALIGN" -p -f 4 "$APK_IN" "$TMP"
"$APKSIGNER" sign \
  --ks "$KEYSTORE" --ks-key-alias "$ALIAS" \
  --ks-pass "file:$PASSFILE" --key-pass "file:$PASSFILE" \
  --v1-signing-enabled true --v2-signing-enabled true --v3-signing-enabled true \
  --out "$APK_OUT" "$TMP"
rm -f "$TMP"

echo "서명 완료: $APK_OUT"
"$APKSIGNER" verify --print-certs "$APK_OUT"
