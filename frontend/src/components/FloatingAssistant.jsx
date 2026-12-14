import { useState } from "react";
import { Download, Send, Sparkles, Trash2, X } from "lucide-react";
import { api, downloadCsv } from "../api/client";

const EXAMPLE_QUESTIONS = [
  "What is the total billed amount and total paid amount?",
  "What is the overall denial rate?",
  "Compare billed amount versus paid amount by insurance type.",
  "Which reason codes occur most frequently for denied claims?",
  "Show monthly claim volume and total paid amount trends.",
  "Show the top 10 providers by total billed amount.",
];

function AssistantMessage({ msg, index }) {
  const [showSql, setShowSql] = useState(false);

  if (!msg.success) {
    return (
      <div className="hud-msg-assistant" style={{ borderColor: "var(--warn)" }}>
        <div style={{ color: "var(--warn)", fontWeight: 600 }}>
          {msg.error || "An unknown error occurred."}
        </div>
        {msg.validated_sql && (
          <pre className="hud-sql-pre">{msg.validated_sql}</pre>
        )}
      </div>
    );
  }

  const answerText = msg.answer || "";
  const hasVerified = answerText.includes("**Verified Database Numbers:**");
  const [dbPart, aiPart] = hasVerified ? answerText.split("\n\n", 2) : ["", answerText];

  return (
    <div className="hud-msg-assistant">
      {hasVerified && (
        <>
          <span className="hud-badge-db">Verified Database Results</span>
          <div style={{ whiteSpace: "pre-wrap", lineHeight: 1.45 }}>
            {dbPart.replace("**Verified Database Numbers:**\n", "")}
          </div>
        </>
      )}
      {(aiPart || !hasVerified) && (
        <>
          <span className="hud-badge-ai">AI Explanation</span>
          <div style={{ whiteSpace: "pre-wrap", lineHeight: 1.45 }}>
            {aiPart || answerText}
          </div>
        </>
      )}

      <div style={{ fontSize: "0.72rem", color: "var(--text-muted)" }}>
        Executed in {Number(msg.execution_time_ms || 0).toFixed(1)} ms • {msg.row_count || 0} row(s)
      </div>

      {msg.validated_sql && (
        <div>
          <button
            type="button"
            className="hud-btn"
            style={{ padding: "0.25rem 0.55rem", fontSize: "0.73rem" }}
            onClick={() => setShowSql((s) => !s)}
          >
            {showSql ? "Hide SQL" : "View Generated SQL"}
          </button>
          {showSql && <pre className="hud-sql-pre">{msg.validated_sql}</pre>}
        </div>
      )}

      {msg.rows && msg.rows.length > 0 && (
        <>
          <div className="hud-table-wrap" style={{ maxHeight: 180 }}>
            <table className="hud-table">
              <thead>
                <tr>
                  {Object.keys(msg.rows[0]).map((col) => (
                    <th key={col}>{col}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {msg.rows.map((row, rIdx) => (
                  <tr key={rIdx}>
                    {Object.keys(msg.rows[0]).map((col) => (
                      <td key={col}>{String(row[col] ?? "")}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <button
            type="button"
            className="hud-btn"
            style={{ width: "fit-content", padding: "0.3rem 0.65rem", fontSize: "0.74rem" }}
            onClick={() => downloadCsv(msg.rows, `zestclaims_query_${index}.csv`)}
          >
            <Download size={13} />
            <span>Export CSV</span>
          </button>
        </>
      )}
    </div>
  );
}

export function FloatingAssistant() {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const sendQuestion = async (questionText) => {
    const trimmed = questionText.trim();
    if (!trimmed || loading) return;

    setMessages((prev) => [...prev, { role: "user", content: trimmed }]);
    setInput("");
    setLoading(true);
    try {
      const response = await api.askChatbot(trimmed);
      setMessages((prev) => [...prev, { role: "assistant", response }]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          response: { success: false, error: err.message || "Request failed." },
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      {open && (
        <div className="hud-drawer" role="dialog" aria-label="AI Claims Assistant">
          <div className="hud-drawer-head">
            <div style={{ display: "flex", alignItems: "center", gap: 8, fontWeight: 700 }}>
              <Sparkles size={16} style={{ color: "var(--accent)" }} />
              <span>AI Claims Assistant</span>
            </div>
            <div style={{ display: "flex", gap: 6 }}>
              {messages.length > 0 && (
                <button
                  type="button"
                  className="hud-btn"
                  style={{ padding: "0.28rem 0.55rem", fontSize: "0.74rem" }}
                  onClick={() => setMessages([])}
                >
                  <Trash2 size={13} />
                  <span>Clear</span>
                </button>
              )}
              <button
                type="button"
                className="hud-btn"
                style={{ padding: "0.28rem 0.5rem" }}
                onClick={() => setOpen(false)}
                aria-label="Minimize AI Assistant"
              >
                <X size={15} />
              </button>
            </div>
          </div>

          <div className="hud-drawer-body">
            {messages.length === 0 ? (
              <>
                <div className="hud-drawer-welcome">
                  <div style={{ fontWeight: 700, marginBottom: 4 }}>Ask ZestClaims AI</div>
                  <div style={{ fontSize: "0.80rem", color: "var(--text-muted)" }}>
                    Query claims, denials, payers, providers, or trends via AST-validated SQL.
                  </div>
                </div>
                <div className="hud-side-label" style={{ marginBottom: 0 }}>
                  Suggested RCM Questions
                </div>
                {EXAMPLE_QUESTIONS.map((q) => (
                  <button
                    key={q}
                    type="button"
                    className="hud-prompt-btn"
                    onClick={() => sendQuestion(q)}
                  >
                    {q}
                  </button>
                ))}
              </>
            ) : (
              messages.map((m, idx) =>
                m.role === "user" ? (
                  <div key={idx} className="hud-msg-user">
                    {m.content}
                  </div>
                ) : (
                  <AssistantMessage key={idx} msg={m.response} index={idx} />
                )
              )
            )}
            {loading && (
              <div style={{ fontSize: "0.80rem", color: "var(--text-muted)" }}>
                Generating SQL, validating AST, and querying database...
              </div>
            )}
          </div>

          <form
            className="hud-drawer-form"
            onSubmit={(e) => {
              e.preventDefault();
              sendQuestion(input);
            }}
          >
            <input
              id="floating-chat-input"
              name="chat_question"
              type="text"
              className="hud-input"
              aria-label="Ask ZestClaims AI a question"
              placeholder="Ask about revenue, denials, payers, or trends..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              disabled={loading}
            />
            <button
              type="submit"
              className="hud-send-btn"
              disabled={loading || !input.trim()}
              aria-label="Send message"
            >
              <Send size={15} />
            </button>
          </form>
        </div>
      )}

      <button
        type="button"
        className="hud-fab"
        onClick={() => setOpen((o) => !o)}
      >
        {open ? <X size={16} /> : <Sparkles size={16} />}
        <span>{open ? "Close AI Assistant" : "AI Claims Assistant"}</span>
      </button>
    </>
  );
}
