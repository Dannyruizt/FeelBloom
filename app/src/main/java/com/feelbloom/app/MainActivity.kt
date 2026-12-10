package com.feelbloom.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.hilt.navigation.compose.hiltViewModel
import com.feelbloom.app.presentation.FeelBloomRoot
import com.feelbloom.app.presentation.FeelBloomViewModel
import com.feelbloom.app.presentation.theme.FeelBloomTheme
import dagger.hilt.android.AndroidEntryPoint

@AndroidEntryPoint
class MainActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        // Barras transparentes con iconos oscuros: el encabezado rosa se extiende bajo la barra de estado.
        val transparent = android.graphics.Color.TRANSPARENT
        enableEdgeToEdge(
            statusBarStyle = SystemBarStyle.light(transparent, transparent),
            navigationBarStyle = SystemBarStyle.light(transparent, transparent),
        )

        setContent {
            FeelBloomTheme {
                // Hilt crea el ViewModel con sus casos de uso; ya no hace falta una factory.
                val viewModel: FeelBloomViewModel = hiltViewModel()
                FeelBloomRoot(viewModel)
            }
        }
    }
}
