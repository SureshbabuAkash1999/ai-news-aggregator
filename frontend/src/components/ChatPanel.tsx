import { useEffect, useRef, useState, type FormEvent } from "react";
import { sendChat, type ChatMessage, type Digest, type Source } from "../api";

interface DisplayMessage extends ChatMessage {
  sources?: Source[];
}

interface Props {
  digest: Digest;
  onClose: () => void;
}

export default function ChatPanel({ digest, onClose }: Props) {
  const [messages, setMessages] = useState<DisplayMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  useEffect(() => {
    inputRef.current?.focus();
    function onKey(e: KeyboardEvent) {
      if (e.key === "Escape") onClose();
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    const question = input.trim();
    if (!question || loading) return;

    setError("");
    setInput("");
    const history: ChatMessage[] = messages.map(({ role, content }) => ({
      role,
      content,
    }));
    setMessages((prev) => [...prev, { role: "user", content: question }]);
    setLoading(true);
    try {
      const res = await sendChat(question, history, digest.id);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: res.answer, sources: res.sources },
      ]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="chat-overlay" onClick={onClose}>
      <div className="chat-panel" onClick={(e) => e.stopPropagation()}>
        <header className="chat-header">
          <div className="chat-header-text">
            <span className={`badge badge-${digest.article_type}`}>
              {digest.article_type}
            </span>
            <h2>{digest.title}</h2>
            <a href={digest.url} target="_blank" rel="noreferrer">
              View original ↗
            </a>
          </div>
          <button className="chat-close" onClick={onClose} aria-label="Close chat">
            ✕
          </button>
        </header>

        <div className="chat-messages">
          {messages.length === 0 && (
            <div className="chat-intro">
              <p className="chat-intro-summary">{digest.summary}</p>
              <p className="chat-intro-hint">
                Ask anything about this story — answers are grounded in the
                aggregated sources.
              </p>
            </div>
          )}

          {messages.map((m, i) => (
            <div key={i} className={`chat-msg chat-msg-${m.role}`}>
              <div className="chat-bubble">{m.content}</div>
              {m.sources && m.sources.length > 0 && (
                <div className="chat-sources">
                  {m.sources.map((s, j) => (
                    <a key={j} href={s.url} target="_blank" rel="noreferrer">
                      {s.title}
                    </a>
                  ))}
                </div>
              )}
            </div>
          ))}

          {loading && (
            <div className="chat-msg chat-msg-assistant">
              <div className="chat-bubble chat-typing">
                <span /><span /><span />
              </div>
            </div>
          )}

          {error && <div className="chat-error">{error}</div>}
          <div ref={bottomRef} />
        </div>

        <form className="chat-input-row" onSubmit={handleSubmit}>
          <input
            ref={inputRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about this topic…"
            disabled={loading}
          />
          <button type="submit" disabled={loading || !input.trim()}>
            Send
          </button>
        </form>
      </div>
    </div>
  );
}
