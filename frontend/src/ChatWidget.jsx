import React, { useState, useEffect } from 'react';

export function ChatWidget() {
  const [open, setOpen] = useState(false);
  const [sessionId, setSessionId] = useState(() => {
    const stored = localStorage.getItem('vantae_chat_session');
    return stored || null;
  });
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');

  // Join or create session on mount
  useEffect(() => {
    if (!sessionId) {
      async function createSession() {
        const res = await fetch('http://127.0.0.1:8000/api/ai/chat/', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({}),
        });
        const { session_id } = await res.json();
        setSessionId(session_id);
        localStorage.setItem('vantae_chat_session', session_id);
        // load history
        loadHistory();
      }
      createSession();
    } else {
      loadHistory();
    }
  }, [sessionId]);

  const loadHistory = async () => {
    try {
      const res = await fetch(
        `http://127.0.0.1:8000/api/ai/chat/${sessionId}/`
      );
      const { messages } = await res.json();
      setMessages(messages);
    } catch (e) {
      console.error('Failed to load chat history', e);
    }
  };

  const sendMessage = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;
    const msg = input;
    setInput('');
    setMessages((prev) => [...prev, { role: 'user', content: msg, timestamp: new Date() }]);
    try {
      const res = await fetch('http://127.0.0.1:8000/api/ai/chat/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: sessionId, message: msg }),
      });
      const { response, new_session_id } = await res.json();
      setSessionId(new_session_id);
      localStorage.setItem('vantae_chat_session', new_session_id);
      setMessages((prev) => [...prev, { role: 'assistant', content: response, timestamp: new Date() }]);
    } catch (err) {
      setMessages((prev) =>
        [...prev, { role: 'assistant', content: 'Sorry, error.', timestamp: new Date() }]
      );
    }
  };

  // Starter chips
  const starterChips = [
    'Quiet 3 BHK in Pune under 1.5 Cr',
    'Compare top Pune villas',
    'Book site visit',
  ];

  return (
    <div>
      {/* Floating pill button */}
      <button
        className="fixed bottom-6 right-6 bg-white border border-[var(--color-border)] rounded-full p-2 shadow-sm hover:bg-[var(--color-surface)] transition-colors"
        onClick={() => setOpen(true)}
        aria-label="Open chat"
      >
        <span className="w-2 h-2 bg-[var(--color-accent)] rounded-full inline-block" />
        <span className="ml-2 text-sm font-medium text-[var(--color-border)]">Ask Vantae</span>
      </button>

      {/* Slide-over drawer */}
      {open && (
        <div
          className="fixed inset-0 bg-black/30 flex items-end z-40"
          onClick={(e) => {
            if (e.target === e.currentTarget) setOpen(false);
          }}
        >
          <div className="w-full max-w-[400px] bg-white max-h-[80vh] flex flex-col overflow-hidden rounded-t-xl shadow-xl">
            {/* Header */}
            <div className="flex items-center justify-between px-6 py-4 border-b border-[var(--color-border)]">
              <span className="text-xl font-semibold">Vantae Homes</span>
              <div className="flex gap-2">
                <button
                  onClick={() => setOpen(false)}
                  className="text-[var(--color-border)] hover:text-[var(--color-accent)]"
                >
                  Close
                </button>
                <button
                  onClick={() => {
                    // new chat – clear session
                    localStorage.removeItem('vantae_chat_session');
                    setSessionId(null);
                    setMessages([]);
                  }}
                  className="text-[var(--color-border)] hover:text-[var(--color-accent)]"
                >
                  New Chat
                </button>
              </div>
            </div>

            {/* Starter chips when no messages */}
            <div className="px-6 py-3 border-b border-[var(--color-border)]">
              {starterChips.map((chip, i) => (
                <button
                  key={i}
                  className="w-full text-left rounded-lg px-3 py-1.5 text-sm text-[var(--color-border)] hover:bg-[var(--color-surface)] mb-1"
                  onClick={() => {
                    setInput(chip);
                    sendMessage({ target: { preventDefault: () => {} } });
                    setOpen(false);
                  }}
                >
                  {chip}
                </button>
              ))}
            </div>

            {/* Chat messages area */}
            <div className="flex-1 overflow-y-auto p-6">
              {messages.map((m, i) => (
                <div
                  key={i}
                  className={`mb-3 ${
                    m.role === 'user' ? 'self-end' : 'self-start'}
                  `}
                >
                  <p className="max-w-[80%] rounded-lg px-3 py-1.5 bg-[var(--color-surface)] text-[var(--color-border)]">
                    {m.content}
                  </p>
                  <p className="text-xs text-[var(--color-border)] opacity-70">
                    {new Date(m.timestamp).toLocaleTimeString()}
                  </p>
                </div>
              ))}

              {/* Input area at bottom */}
              <form
                onSubmit={sendMessage}
                className="mt-4 flex gap-2 p-3 bg-[var(--color-surface)] rounded-lg"
              >
                <input
                  type="text"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  placeholder="Type a message…"
                  className="flex-1 border rounded-lg px-3 py-1 text-sm bg-white"
                />
                <button
                  type="submit"
                  className="bg-[var(--color-accent)] text-white rounded-lg px-4 py-1.5 text-sm hover:bg-[var(--color-accent-hover)]"
                >
                  Send
                </button>
              </form>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
