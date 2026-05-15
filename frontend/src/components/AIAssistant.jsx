import { useState } from 'react';
import { aiSuggest } from '../api';

export default function AIAssistant({ context, gateLabel }) {
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState('');
  const [error, setError] = useState('');
  const [customPrompt, setCustomPrompt] = useState('');

  const ask = async (prompt) => {
    setLoading(true);
    setError('');
    setResponse('');
    try {
      const fullPrompt = `You are an AI governance expert helping with the OASIS framework for Agentic AI evaluation.
Context: ${context}
Gate: ${gateLabel}

${prompt}

Provide concise, practical guidance in 3-5 bullet points.`;
      const res = await aiSuggest(fullPrompt);
      setResponse(res.data.response);
    } catch (e) {
      if (e.response?.status === 503) {
        setError('⚠️ Ollama is not running. Run: ollama serve (then ollama pull llama3.2)');
      } else {
        setError(e.response?.data?.detail || 'AI request failed');
      }
    } finally {
      setLoading(false);
    }
  };

  const suggestions = [
    `Suggest key evaluation criteria for this gate`,
    `What are common risks at this stage of AI implementation?`,
    `How should we score this use case for maximum ROI?`,
    `What Oracle integration patterns work best here?`,
  ];

  return (
    <div className="bg-indigo-50 border border-indigo-200 rounded-xl p-4">
      <div className="flex items-center gap-2 mb-3">
        <div className="w-6 h-6 bg-indigo-600 rounded-full flex items-center justify-center text-white text-xs font-bold">AI</div>
        <span className="text-sm font-semibold text-indigo-800">AI Assistant (Ollama)</span>
        {loading && <span className="text-xs text-indigo-500 animate-pulse">Thinking...</span>}
      </div>

      <div className="flex flex-wrap gap-2 mb-3">
        {suggestions.map((s, i) => (
          <button
            key={i}
            onClick={() => ask(s)}
            disabled={loading}
            className="text-xs bg-white border border-indigo-200 text-indigo-700 px-2 py-1 rounded-full hover:bg-indigo-100 transition-colors disabled:opacity-50"
          >
            {s}
          </button>
        ))}
      </div>

      <div className="flex gap-2 mb-3">
        <input
          type="text"
          value={customPrompt}
          onChange={e => setCustomPrompt(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && customPrompt && ask(customPrompt)}
          placeholder="Ask anything about this gate..."
          className="flex-1 text-xs border border-indigo-200 rounded-lg px-3 py-2 focus:outline-none focus:ring-1 focus:ring-indigo-500 bg-white"
        />
        <button
          onClick={() => customPrompt && ask(customPrompt)}
          disabled={loading || !customPrompt}
          className="text-xs bg-indigo-600 text-white px-3 py-1 rounded-lg hover:bg-indigo-700 disabled:opacity-50"
        >
          Ask
        </button>
      </div>

      {error && (
        <div className="text-xs text-red-600 bg-red-50 border border-red-200 rounded-lg p-2">{error}</div>
      )}

      {response && (
        <div className="text-xs text-slate-700 bg-white border border-indigo-100 rounded-lg p-3 whitespace-pre-wrap leading-relaxed max-h-48 overflow-y-auto">
          {response}
        </div>
      )}
    </div>
  );
}
