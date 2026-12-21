# 오늘뭐봐 릴리스 서명 안내

앱 ID `com.gamebebe.enterradar`, 현재 버전 **1.2.16 (versionCode 20)**.

## 키는 어디에 있나

릴리스 키는 **저장소에 커밋하지 않는다**. `.gitignore`에 `*.jks`, `*.keystore`, `keystore.properties`가 들어 있다.

| 항목 | 값 |
| --- | --- |
| 키 파일 | `~/.keystore/oneulmwobwa-release.jks` (PKCS12) |
| 비밀번호 | `~/.keystore/pass.txt` (파일 권한 600) |
| 별칭(alias) | `oneulmwobwa` |
| 키 | RSA 4096bit, 유효기간 10,000일 (~2054-05) |
| SHA-256 지문 | `02:8C:F4:B0:39:A0:12:F5:44:12:F0:B5:5D:45:08:66:4F:EF:8E:0D:21:86:85:F3:9B:20:E4:0E:D6:C6:39:CC` |

> 이 파일을 잃으면 **같은 앱으로 업데이트를 올릴 수 없다**. 키 파일과 `pass.txt`를 서로 다른 두 곳(개인 클라우드 + USB 등)에 백업한다. 비밀번호를 잊어도 복구할 수 없다.

## 새 키를 만들 때

```bash
tools/gen_keystore.sh          # 이미 키가 있으면 거부한다
FORCE=1 tools/gen_keystore.sh  # 정말 새로 만들 때만 (기존 설치본 업데이트 불가)
```

`keytool`이 필요하다. 이 작업 환경에는 JDK가 기본으로 없어서 Temurin JDK 17을 `~/.local/jdk-17.0.21.1+2`에 풀어 두고 썼다. 다른 기기에서는 JDK 17을 설치하면 된다.

## 빌드·서명 흐름

1. `main`에 `app/**` 변경을 푸시하면 **GitHub Actions**(`.github/workflows/android-build.yml`)가
   - `assembleDebug` (debug APK)
   - `bundleRelease` (unsigned AAB)
   를 만들고 아티팩트 `enter-radar-builds`로 올린다.
   (워크플로 파일은 GitHub App 권한상 수정할 수 없어 release APK를 직접 만들지 않는다. AAB를 받아 로컬에서 APK로 바꾼다.)
2. 아티팩트의 `bundle/release/app-release.aab`를 받아 universal APK로 바꾸면서 서명한다.

```bash
tools/aab_to_apk.sh app-release.aab builds/oneulmwobwa-1.2.7.apk
```

   `bundletool.jar`가 필요하다(`BUNDLETOOL` 환경변수로 경로 지정, 기본 `~/.local/bundletool.jar`).

3. `builds/oneulmwobwa-1.2.7.apk`를 커밋한다(`*.apk`가 ignore라 `git add -f`).

unsigned APK를 따로 받았다면 `tools/sign_release.sh <unsigned.apk> <out.apk>`로 zipalign + 서명할 수 있다.

로컬에 `keystore.properties`를 두면 Gradle이 release 빌드를 직접 서명한다(이 파일도 커밋 금지).

```
storeFile=/home/<user>/.keystore/oneulmwobwa-release.jks
storePassword=...
keyAlias=oneulmwobwa
keyPassword=...
```

## 서명 확인

```bash
apksigner verify --print-certs builds/oneulmwobwa-1.2.7.apk
```

- 서명이 다르면 기존 앱 위에 설치되지 않는다. **이전 debug APK를 설치한 폰은 앱을 지우고 새로 설치**해야 한다.
- Play 스토어에 올릴 AAB도 같은 키로 서명해야 한다. (Play 앱 서명을 쓰면 업로드 키만 같으면 된다.)
