package com.feelbloom.app.di

import com.feelbloom.app.data.repository.DataStoreEmotionRepository
import com.feelbloom.app.domain.repository.EmotionRepository
import dagger.Binds
import dagger.Module
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

/** Une cada interfaz de domain con su implementación en data. */
@Module
@InstallIn(SingletonComponent::class)
abstract class RepositoryModule {

    @Binds
    @Singleton
    abstract fun bindEmotionRepository(impl: DataStoreEmotionRepository): EmotionRepository
}
