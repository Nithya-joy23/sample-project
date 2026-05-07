package com.example.overthinkingai

import retrofit2.Call
import retrofit2.http.Body
import retrofit2.http.POST

// The request body model
data class OverthinkRequest(
    val input_text: String,
    val mode: String
)

// The response body model
data class OverthinkResponse(
    val lines: List<String>
)

interface OverthinkApiService {
    @POST("api/overthink")
    fun generateOverthinking(@Body request: OverthinkRequest): Call<OverthinkResponse>
}
