import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { clearToken, getDigests, type Digest } from "../api";
import ChatPanel from "../components/ChatPanel";

const SOURCE_LABELS: Record<string, string> = {
  youtube: "YouTube",
  openai: "OpenAI",
  anthropic: "Anthropic",
};

export default function Dashboard() {
  const [digests, setDigests] = useState<Digest[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [filter, setFilter] = useState<string>("all");
  const [active, setActive] = useState<Digest | null>(null);
  const navigate = useNavigate();

  useEffect(() => {
    getDigests()
      .then(setDigests)
      .catch((err) =>
        setError(err instanceof Error ? err.message : "Failed to load digests"),
      )
      .finally(() => setLoading(false));
  }, []);

  function logout() {
    clearToken();
    navigate("/login");
  }

  const visible =
    filter === "all"
      ? digests
      : digests.filter((d) => d.article_type === filter);

  return (
    <div className="dashboard">
      <header className="topbar">
        <h1>
          <span className="logo-dot" /> AI News
        </h1>
        <div className="topbar-filters">
          {["all", "openai", "anthropic", "youtube"].map((f) => (
            <button
              key={f}
              className={`filter-btn ${filter === f ? "active" : ""}`}
              onClick={() => setFilter(f)}
            >
              {f === "all" ? "All" : SOURCE_LABELS[f]}
            </button>
          ))}
        </div>
        <button className="logout-btn" onClick={logout}>
          Log out
        </button>
      </header>

      {loading && (
        <div className="grid">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="tile tile-skeleton" />
          ))}
        </div>
      )}

      {error && <div className="page-error">{error}</div>}

      {!loading && !error && visible.length === 0 && (
        <div className="empty-state">
          No digests yet — run the pipeline to pull in the latest AI news.
        </div>
      )}

      <div className="grid">
        {visible.map((d) => (
          <article
            key={d.id}
            className="tile"
            onClick={() => setActive(d)}
            tabIndex={0}
            onKeyDown={(e) => e.key === "Enter" && setActive(d)}
          >
            <div className="tile-top">
              <span className={`badge badge-${d.article_type}`}>
                {SOURCE_LABELS[d.article_type] ?? d.article_type}
              </span>
              <time>{new Date(d.created_at).toLocaleDateString()}</time>
            </div>
            <h3>{d.title}</h3>
            <p>{d.summary}</p>
            <span className="tile-cta">Chat about this →</span>
          </article>
        ))}
      </div>

      {active && <ChatPanel digest={active} onClose={() => setActive(null)} />}
    </div>
  );
}
