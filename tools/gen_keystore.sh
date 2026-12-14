#!/usr/bin/env bash
# 릴리스 서명 키를 만든다. 키와 비밀번호는 저장소 밖($HOME/.keystore)에만 남는다.
# 이미 키가 있으면 덮어쓰지 않는다. 정말 새로 만들 때만 FORCE=1.
set -euo pipefail

KEYSTORE_DIR="${KEYSTORE_DIR:-$HOME/.keystore}"
KEYSTORE="$KEYSTORE_DIR/oneulmwobwa-release.jks"
PASSFILE="$KEYSTORE_DIR/pass.txt"
PROPS="$KEYSTORE_DIR/keystore.properties"
ALIAS="${KEY_ALIAS:-oneulmwobwa}"
DNAME="${DNAME:-CN=Oneulmwobwa, OU=Gamebebe, O=Gamebebe, L=Yongin-si, ST=Gyeonggi-do, C=KR}"

if ! command -v keytool >/dev/null 2>&1; then
  echo "keytool이 없습니다. JDK 17을 설치하거나 JAVA_HOME/bin을 PATH에 넣으세요." >&2
  exit 1
fi

mkdir -p "$KEYSTORE_DIR"
chmod 700 "$KEYSTORE_DIR"

if [ -f "$KEYSTORE" ] && [ "${FORCE:-0}" != "1" ]; then
  echo "이미 키가 있습니다: $KEYSTORE"
  echo "새로 만들면 기존 앱 업데이트가 끊깁니다. 정말 새로 만들려면 FORCE=1로 실행하세요." >&2
  exit 2
fi

umask 077
openssl rand -hex 24 > "$PASSFILE"
chmod 600 "$PASSFILE"

keytool -genkeypair \
  -keystore "$KEYSTORE" \
  -storetype PKCS12 \
  -alias "$ALIAS" \
  -keyalg RSA -keysize 4096 -validity 10000 \
  -dname "$DNAME" \
  -storepass "$(cat "$PASSFILE")" \
  -keypass "$(cat "$PASSFILE")"

cat > "$PROPS" <<EOF
storeFile=$KEYSTORE
storePassword=$(cat "$PASSFILE")
keyAlias=$ALIAS
keyPassword=$(cat "$PASSFILE")
EOF
chmod 600 "$PROPS"

echo "키 생성 완료: $KEYSTORE"
echo "비밀번호 파일: $PASSFILE (백업 필수, 저장소에 커밋 금지)"
keytool -list -v -keystore "$KEYSTORE" -storepass "$(cat "$PASSFILE")" | grep -E "Alias name|Valid from|SHA256:"
