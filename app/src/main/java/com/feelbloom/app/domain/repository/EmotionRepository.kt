package com.feelbloom.app.domain.repository

import com.feelbloom.app.domain.model.EmotionRecord
import kotlinx.coroutines.flow.Flow

/**
 * Contrato de acceso a los registros emocionales. Vive en domain para que los casos de uso
 * no sepan si los datos vienen de DataStore, Room o la API; la implementación está en data.
 */
interface EmotionRepository {
    val records: Flow<List<EmotionRecord>>

    suspend fun add(record: EmotionRecord)

    /** Cambia emoción y nota conservando id y fecha originales (RF-06). */
    suspend fun update(id: String, emotionId: String, note: String)

    suspend fun delete(id: String)
}
