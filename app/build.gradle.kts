import java.util.Properties

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

// 릴리스 서명 키는 저장소에 두지 않는다.
// 로컬에 keystore.properties(저장소 밖)가 있을 때만 release 빌드에 서명이 붙고,
// 없으면 지금처럼 unsigned로 빌드된다(CI는 unsigned로 뽑은 뒤 apksigner로 서명).
val keystorePropsFile = rootProject.file("keystore.properties")
val keystoreProps = Properties()
if (keystorePropsFile.exists()) {
    keystorePropsFile.inputStream().use { keystoreProps.load(it) }
}

android {
    namespace = "com.gamebebe.enterradar"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.gamebebe.enterradar"
        minSdk = 24
        targetSdk = 36
        versionCode = 19
        versionName = "1.2.15"
    }

    // v1.2.14: 페이지(AndroidNotify.getVersionCode)가 설치된 앱의 versionCode 를 읽어
    //          원격 data.json 의 latest_app_version_code 와 비교한다.
    buildFeatures {
        buildConfig = true
    }

    signingConfigs {
        if (keystorePropsFile.exists()) {
            create("release") {
                storeFile = rootProject.file(keystoreProps.getProperty("storeFile"))
                storePassword = keystoreProps.getProperty("storePassword")
                keyAlias = keystoreProps.getProperty("keyAlias")
                keyPassword = keystoreProps.getProperty("keyPassword")
            }
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
            if (keystorePropsFile.exists()) {
                signingConfig = signingConfigs.getByName("release")
            }
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
}

dependencies {
    implementation("androidx.core:core-ktx:1.13.1")
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("com.google.android.gms:play-services-ads:23.3.0")
    // v1.2.13: 찜한 작품 D-1·당일 아침 알림을 위한 일일 백그라운드 작업
    implementation("androidx.work:work-runtime-ktx:2.9.1")
}
