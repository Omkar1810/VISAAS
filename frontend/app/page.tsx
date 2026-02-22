"use client";
import React, { useState } from 'react';

export default function VideoEditor() {
  const [query, setQuery] = useState("");
  const [response, setResponse] = useState("");
  const [loading, setLoading] = useState(false);

const handleProcess = async () => {
    if (!query.trim()) return;

    setLoading(true);
    setResponse(""); // Clear previous results

    try {
      const res = await fetch("http://127.0.0.1:8000/edit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query }), 
      });

      // 1. Check if the server actually sent a successful response
      if (!res.ok) {
        const errorData = await res.json().catch(() => ({}));
        throw new Error(errorData.result || `Server Error: ${res.status}`);
      }

      const data = await res.json();

      // 2. The Unpacker: Check if data.result is an object or a string
      // This prevents the "Objects are not valid as a React child" error
      let processedResult = "";

      if (data.result && typeof data.result === 'object') {
        // Try to get content (LangChain) or text; otherwise, stringify the whole thing
        processedResult = data.result.content || data.result.text || JSON.stringify(data.result, null, 2);
      } else {
        processedResult = data.result || "AI returned an empty response.";
      }

      setResponse(processedResult);

    } catch (error) {
      console.error("Fetch Error:", error);
      // Display the specific error message in the UI so you know what failed
      setResponse(error instanceof Error ? error.message : "Failed to connect to backend.");
    } finally {
      setLoading(false);
    }
  };
  return (
    <main className="min-h-screen bg-slate-900 text-white p-8">
      <div className="max-w-3xl mx-auto space-y-8">
        <header className="text-center">
          <h1 className="text-4xl font-bold text-blue-400">🎬 Video AI Agent</h1>
          <p className="text-slate-400 mt-2">Automate your video edits with AI</p>
        </header>

        {/* Input Section */}
        <div className="bg-slate-800 p-6 rounded-xl shadow-lg border border-slate-700">
          <textarea
            className="w-full bg-slate-900 border border-slate-600 rounded-lg p-4 text-white focus:ring-2 focus:ring-blue-500 outline-none"
            rows={4}
            placeholder="Example: Get info for 'input.mp4' and cut it from 0 to 10 seconds..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <button
            onClick={handleProcess}
            disabled={loading}
            className={`mt-4 w-full py-3 rounded-lg font-semibold transition ${
              loading ? "bg-slate-600 cursor-not-allowed" : "bg-blue-600 hover:bg-blue-500"
            }`}
          >
            {loading ? "AI is thinking and processing..." : "Run AI Automation"}
          </button>
        </div>

        {/* Result Section */}
        {response && (
          <div className="bg-slate-800 p-6 rounded-xl border border-blue-500/30">
            <h2 className="text-sm font-uppercase tracking-wider text-blue-400 mb-2">Agent Response:</h2>
            <p className="text-slate-200 whitespace-pre-wrap">{response}</p>
          </div>
        )}
      </div>
    </main>
  );
}
