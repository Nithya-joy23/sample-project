package com.example.overthinkingai

import android.os.Bundle
import android.view.View
import android.widget.Button
import android.widget.EditText
import android.widget.ProgressBar
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import com.google.android.material.chip.ChipGroup
import retrofit2.Call
import retrofit2.Callback
import retrofit2.Response

class MainActivity : AppCompatActivity() {

    private lateinit var inputEditText: EditText
    private lateinit var modeChipGroup: ChipGroup
    private lateinit var generateButton: Button
    private lateinit var resultRecyclerView: RecyclerView
    private lateinit var progressBar: ProgressBar

    // We'll use a simple adapter (You would create an adapter class for the RecyclerView)
    private lateinit var adapter: ThoughtAdapter

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        inputEditText = findViewById(R.id.inputEditText)
        modeChipGroup = findViewById(R.id.modeChipGroup)
        generateButton = findViewById(R.id.generateButton)
        resultRecyclerView = findViewById(R.id.resultRecyclerView)
        progressBar = findViewById(R.id.progressBar)

        adapter = ThoughtAdapter(emptyList())
        resultRecyclerView.layoutManager = LinearLayoutManager(this)
        resultRecyclerView.adapter = adapter

        generateButton.setOnClickListener {
            val input = inputEditText.text.toString().trim()
            if (input.isEmpty()) {
                Toast.makeText(this, "Please enter a situation!", Toast.LENGTH_SHORT).show()
                return@setOnClickListener
            }

            val selectedMode = getSelectedMode()
            
            // Show loading
            progressBar.visibility = View.VISIBLE
            resultRecyclerView.visibility = View.GONE

            // Make API Call
            val request = OverthinkRequest(input_text = input, mode = selectedMode)
            RetrofitClient.instance.generateOverthinking(request)
                .enqueue(object : Callback<OverthinkResponse> {
                    override fun onResponse(
                        call: Call<OverthinkResponse>,
                        response: Response<OverthinkResponse>
                    ) {
                        progressBar.visibility = View.GONE
                        if (response.isSuccessful && response.body() != null) {
                            val lines = response.body()!!.lines
                            showAnimatedLines(lines)
                        } else {
                            Toast.makeText(this@MainActivity, "API Error", Toast.LENGTH_SHORT).show()
                        }
                    }

                    override fun onFailure(call: Call<OverthinkResponse>, t: Throwable) {
                        progressBar.visibility = View.GONE
                        Toast.makeText(this@MainActivity, "Network Error: ${t.message}", Toast.LENGTH_LONG).show()
                    }
                })
        }
    }

    private fun getSelectedMode(): String {
        return when (modeChipGroup.checkedChipId) {
            R.id.chipAnxiety -> "Anxiety"
            R.id.chipComedy -> "Comedy"
            R.id.chipDark -> "Dark"
            R.id.chipPhilosophy -> "Philosophy"
            else -> "Anxiety" // Default
        }
    }

    private fun showAnimatedLines(lines: List<String>) {
        resultRecyclerView.visibility = View.VISIBLE
        // Update adapter
        adapter.updateData(lines)
        // Bonus: In a real app, you'd add a staggered animation here!
    }
}
