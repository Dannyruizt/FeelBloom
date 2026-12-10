package com.feelbloom.app.data.repository

import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.emptyPreferences
import androidx.datastore.preferences.core.stringPreferencesKey
import com.feelbloom.app.data.local.RecordJson
import com.feelbloom.app.domain.model.EmotionRecord
import com.feelbloom.app.domain.repository.EmotionRepository
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.map
import java.io.IOException
import javax.inject.Inject
import javax.inject.Singleton

/**
 * Implementación local de la versión 1.0: los registros viven en DataStore como un JSON.
 * Se reemplaza por la implementación con API + Room al conectar P1 con el backend.
 */
@Singleton
class DataStoreEmotionRepository @Inject constructor(
    private val store: DataStore<Preferences>,
) : EmotionRepository {

    private val recordsKey = stringPreferencesKey("records_json")

    override val records: Flow<List<EmotionRecord>> = store.data
        .catch { error ->
            if (error is IOException) emit(emptyPreferences()) else throw error
        }
        .map { prefs -> RecordJson.decode(prefs[recordsKey]) }

    // DataStore.edit es atómico y se ejecuta fuera del hilo principal (RNF-06).

    override suspend fun add(record: EmotionRecord) {
        store.edit { prefs ->
            val current = RecordJson.decode(prefs[recordsKey])
            if (current.none { it.id == record.id }) { // evita duplicados (RNF-10)
                prefs[recordsKey] = RecordJson.encode(current + record)
            }
        }
    }

    override suspend fun update(id: String, emotionId: String, note: String) {
        store.edit { prefs ->
            val updated = RecordJson.decode(prefs[recordsKey]).map {
                if (it.id == id) it.copy(emotionId = emotionId, note = note) else it
            }
            prefs[recordsKey] = RecordJson.encode(updated)
        }
    }

    override suspend fun delete(id: String) {
        store.edit { prefs ->
            val remaining = RecordJson.decode(prefs[recordsKey]).filterNot { it.id == id }
            prefs[recordsKey] = RecordJson.encode(remaining)
        }
    }
}
