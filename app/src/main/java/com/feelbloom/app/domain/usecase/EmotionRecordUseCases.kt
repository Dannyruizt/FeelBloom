package com.feelbloom.app.domain.usecase

import com.feelbloom.app.domain.model.EmotionRecord
import com.feelbloom.app.domain.repository.EmotionRepository
import kotlinx.coroutines.flow.Flow
import javax.inject.Inject

/** Registros del paciente; se vuelve a emitir cada vez que se agrega, edita o elimina uno (RF-11). */
class ObserveEmotionRecordsUseCase @Inject constructor(
    private val repository: EmotionRepository,
) {
    operator fun invoke(): Flow<List<EmotionRecord>> = repository.records
}

/** HU-05 · Registrar una emoción. */
class AddEmotionRecordUseCase @Inject constructor(
    private val repository: EmotionRepository,
) {
    suspend operator fun invoke(record: EmotionRecord) = repository.add(record)
}

/** HU-06 · Editar emoción y nota; id y fecha se conservan (RF-06). */
class UpdateEmotionRecordUseCase @Inject constructor(
    private val repository: EmotionRepository,
) {
    suspend operator fun invoke(id: String, emotionId: String, note: String) =
        repository.update(id, emotionId, note)
}

/** HU-06 · Eliminar un registro (la confirmación la pide la UI antes, RN-10). */
class DeleteEmotionRecordUseCase @Inject constructor(
    private val repository: EmotionRepository,
) {
    suspend operator fun invoke(id: String) = repository.delete(id)
}
