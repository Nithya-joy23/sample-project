package com.example.overthinkingai

import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.TextView
import androidx.recyclerview.widget.RecyclerView

class ThoughtAdapter(private var thoughts: List<String>) : 
    RecyclerView.Adapter<ThoughtAdapter.ThoughtViewHolder>() {

    class ThoughtViewHolder(view: View) : RecyclerView.ViewHolder(view) {
        val thoughtTextView: TextView = view.findViewById(R.id.thoughtLineTextView)
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): ThoughtViewHolder {
        val view = LayoutInflater.from(parent.context)
            .inflate(R.layout.item_thought_line, parent, false)
        return ThoughtViewHolder(view)
    }

    override fun onBindViewHolder(holder: ThoughtViewHolder, position: Int) {
        holder.thoughtTextView.text = thoughts[position]
    }

    override fun getItemCount() = thoughts.size

    fun updateData(newThoughts: List<String>) {
        thoughts = newThoughts
        notifyDataSetChanged()
    }
}
