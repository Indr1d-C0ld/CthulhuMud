plugins {
  alias(libs.plugins.android.application)
  alias(libs.plugins.compose.compiler)
}

android {
  namespace = "army.dns.timrouter.cthulhumud.regia"
  // la piattaforma si chiama android-37.0: "compileSdk = 37" non si risolve
  compileSdk { version = release(37) { minorApiLevel = 0 } }
  defaultConfig {
    applicationId = "army.dns.timrouter.cthulhumud.regia"
    minSdk = 28
    // Audit del 15 dicembre 2026 (APP-26): target alla piattaforma con cui si compila. Con la 37 la
    // rete locale (Balthasar in casa) chiede il permesso ACCESS_LOCAL_NETWORK: vedi ReteLocale.kt.
    targetSdk = 37
    versionCode = 3
    versionName = "1.0.2"
  }

  buildTypes {
    release {
      isMinifyEnabled = true
      isShrinkResources = true
      proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
    }
  }
  compileOptions {
    sourceCompatibility = JavaVersion.VERSION_17
    targetCompatibility = JavaVersion.VERSION_17
  }
  buildFeatures {
    compose = true
    aidl = false
    buildConfig = true
    shaders = false
  }
  packaging {
    resources {
      excludes += "/META-INF/{AL2.0,LGPL2.1}"
    }
  }
}

kotlin {
  jvmToolchain(21)
}

dependencies {
  val composeBom = platform(libs.androidx.compose.bom)
  implementation(composeBom)
  implementation(libs.androidx.core.ktx)
  implementation(libs.androidx.lifecycle.runtime.ktx)
  implementation(libs.androidx.activity.compose)
  implementation(libs.androidx.lifecycle.runtime.compose)
  implementation(libs.androidx.lifecycle.viewmodel.compose)
  implementation(libs.androidx.compose.ui)
  implementation(libs.androidx.compose.ui.tooling.preview)
  implementation(libs.androidx.compose.material3)
  implementation(libs.kotlinx.coroutines.android)
  debugImplementation(libs.androidx.compose.ui.tooling)
  // controllo in secondo piano per le notifiche (gioco acceso o spento, giocatori che entrano, eventi importanti)
  implementation(libs.androidx.work)
  // Audit del 15 dicembre 2026 (APP-21): prove JVM delle funzioni pure (./gradlew testDebugUnitTest)
  testImplementation(libs.junit)
  testImplementation(libs.json)
}
