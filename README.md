# FeelBloom

FeelBloom 2.0 conecta a pacientes que llevan un registro emocional con el profesional que los acompaña.
La app solo registra, cuenta y calcula porcentajes: no analiza ni diagnostica (RN-08).

El repositorio tiene dos partes:

- `app/`: la aplicación Android.
- `backend/`: la API REST en Django (ver `backend/README.md`).

**Stack de la app:** Kotlin · Jetpack Compose (Material 3) · MVVM + Clean Architecture · Hilt ·
Retrofit 3 + kotlinx.serialization + OkHttp · DataStore · Version Catalog · minSdk 26 (Android 8).

## Cómo abrirla

1. Abre la carpeta `FeelBloom` con **Android Studio** y espera la sincronización de Gradle.
2. Gradle usa el JDK 21 definido en `gradle/gradle-daemon-jvm.properties`.
3. Para hablar con la API local, arráncala con `python manage.py runserver 0.0.0.0:8000`;
   en modo debug la app la busca en `http://10.0.2.2:8000/api/` (tu computadora vista desde el emulador).
4. Ejecuta `app` en un emulador o dispositivo con Android 8 o superior.
5. Pruebas unitarias: `./gradlew test`.

> Si Gradle avisa de que `compileSdk 35` no está probado con AGP 8.5.2, es solo una advertencia.

## Estructura (Clean Architecture + MVVM)

```
app/src/main/java/com/feelbloom/app/
├── FeelBloomApp.kt (@HiltAndroidApp) · MainActivity.kt (@AndroidEntryPoint)
├── domain/
│   ├── model/        Emotion + EmotionCatalog (8 emociones) · EmotionRecord
│   ├── repository/   EmotionRepository (interfaz)
│   ├── usecase/      Observe / Add / Update / DeleteEmotionRecordUseCase
│   └── stats/        Period · RecordFilter · StatsCalculator · WeekComparison (lógica pura, con pruebas)
├── data/
│   ├── local/        RecordJson
│   └── repository/   DataStoreEmotionRepository (implementa EmotionRepository)
├── di/               StorageModule · RepositoryModule · NetworkModule (Retrofit, OkHttp, Json)
└── presentation/
    ├── FeelBloomViewModel · FeelBloomUiState   estado inmutable expuesto con StateFlow
    ├── FeelBloomRoot       menú lateral, navegación y diálogos
    ├── screens/            Home · History · Stats
    ├── components/         tarjetas, botones, selector de periodo…
    └── theme/              paleta pastel de Figma + fuente Inika
```

Flujo: pantalla → evento al `FeelBloomViewModel` → caso de uso → `EmotionRepository` (interfaz en `domain`)
→ implementación en `data` → el `Flow` de registros actualiza el `StateFlow` → Compose recompone.
El ViewModel solo conoce casos de uso, y Hilt provee todas las dependencias desde `di/`.

## Dónde está cada requerimiento

| Requerimiento | Dónde |
|---|---|
| RF-01 Pantalla principal | `HomeScreen` |
| RF-02 Tarjetas de emociones | `EmotionCatalog` + `EmotionTile` |
| RF-03/04 Registrar y validar | `FeelBloomViewModel.submit()` |
| RF-05 Historial (más reciente primero) | `HistoryScreen`, orden en `buildState` |
| RF-06 Editar conservando id y fecha | `DataStoreEmotionRepository.update` |
| RF-07 / RN-10 Eliminar con confirmación | diálogo en `FeelBloomRoot` |
| RF-08 Filtro por periodo | `Period`, `RecordFilter`, `PeriodSelector` |
| RF-09/10 Estadísticas | `StatsCalculator`, `StatsScreen` |
| RF-11/12 Actualización y persistencia | `Flow` de DataStore → `StateFlow` |
| RF-13 Navegación | menú lateral en `FeelBloomRoot` |
| RNF-09 Privacidad | HTTPS obligatorio salvo la API local (`network_security_config.xml`), `allowBackup=false` |

## Decisiones frente al prototipo de Figma

- **Texto de los botones oscuro** Se cambia en `FeelColors.OnButton` (`presentation/theme/Theme.kt`).
- **Botones y chips de 36 dp** de alto (en Figma 22 dp) para tener un área táctil razonable.
- **Eliminar:** Aquí se elimina desde el formulario de edición (botón *Eliminar*) o tocando un registro del Historial.
- **Registros de días anteriores:** se editan o eliminan tocándolos en el Historial; "Editar registro" en Inicio
  lista solo los de hoy, como en el prototipo.
- **Filtro por periodo** (RF-08) aparece en "Ver registro completo" del Historial y en Estadísticas.

## Fuente

Inika (Google Fonts, licencia SIL OFL) en `res/font/`.
