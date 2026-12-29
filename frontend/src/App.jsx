
import { useState, useRef, useEffect } from "react";
import {
  Cloud, Plus, Send, FileText,
  ExternalLink, Sparkles, LoaderCircle,
  MessageSquare, AlertCircle
} from "lucide-react";
import "./App.css";

const suggestions = [
  "What is the company's leave policy?",
  "What is the refund window?",
  "What is the annual learning budget?",
  "Within how many days must travel expense claims be submitted?"
];

function App() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth"
    });
  }, [messages, loading]);

  async function askQuestion(value) {
    const text = value.trim();

    if (!text || loading) return;

    setMessages(prev => [
      ...prev,
      { role: "user", content: text }
    ]);

    setQuestion("");
    setLoading(true);

    try {
      const response = await fetch(
        "/api/ask",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            question: text
          })
        }
      );

      if (!response.ok) {
        throw new Error("Request failed");
      }

      const data = await response.json();

      setMessages(prev => [
        ...prev,
        {
          role: "assistant",
          content: data.answer,
          sources: data.sources || [],
          retrievedChunks: data.retrieved_chunks
        }
      ]);
    } catch (error) {
      setMessages(prev => [
        ...prev,
        {
          role: "assistant",
          content:
            "Unable to connect to Nimbus. Please check the backend and try again.",
          error: true
        }
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <Cloud size={30} />
          <span>Nimbus AI</span>
        </div>

        <p className="brand-subtitle">
          Enterprise Knowledge Assistant
        </p>

        <button
          className="new-chat"
          disabled={loading}
          onClick={() => {
            setMessages([]);
            setQuestion("");
          }}
        >
          <Plus size={18} />
          New conversation
        </button>

        <div className="sidebar-label">
          WORKSPACE
        </div>

        <div className="nav-item">
          <MessageSquare size={18} />
          Knowledge Assistant
        </div>

        <div className="sidebar-footer">
          <span className="status-dot" />
          Nimbus RAG Workspace
        </div>
      </aside>

      <main className="main">
        <header className="header">
          <div>
            <h2>Knowledge Assistant</h2>
            <p>Powered by retrieval-augmented generation</p>
          </div>
          <span className="header-tag">Nimbus AI</span>
        </header>

        <section className="chat-area">
          {messages.length === 0 && (
            <div className="welcome">
              <div className="welcome-icon">
                <Sparkles size={32} />
              </div>

              <h1>How can I help you today?</h1>

              <p>
                Ask questions about company policies,
                procedures and internal documents.
              </p>

              <div className="suggestions">
                {suggestions.map(text => (
                  <button
                    key={text}
                    onClick={() => askQuestion(text)}
                  >
                    <FileText size={18} />
                    {text}
                  </button>
                ))}
              </div>
            </div>
          )}

          {messages.map((message, index) => (
            <div
              key={index}
              className={`message ${message.role}`}
            >
              <div className="message-label">
                {message.role === "user"
                  ? "You"
                  : "Nimbus AI"}
              </div>

              <div className="message-content">
                {message.error && (
                  <AlertCircle size={18} />
                )}
                {message.content}
              </div>

              {message.sources?.length > 0 && (
                <div className="sources">
                  <h4>Retrieved sources</h4>

                  {message.sources.map(source => (
                    <div
                      className="source-card"
                      key={source.source_id}
                    >
                      <FileText size={19} />

                      <div className="source-info">
                        <strong>
                          [Source {source.source_id}]{" "}
                          {source.file_name}
                        </strong>

                        <small>
                          {source.folder_path}
                          {" · Similarity: "}
                          {source.score}
                        </small>
                      </div>

                      {source.url &&
                        /^https:\/\//i.test(source.url) && (
                        <a
                          href={source.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          aria-label="Open source document"
                        >
                          <ExternalLink size={17} />
                        </a>
                      )}
                    </div>
                  ))}

                  <small>
                    Retrieved chunks:{" "}
                    {message.retrievedChunks}
                  </small>
                </div>
              )}
            </div>
          ))}

          {loading && (
            <div className="loading">
              <LoaderCircle
                className="spinner"
                size={20}
              />
              Searching documents and generating answer...
            </div>
          )}

          <div ref={bottomRef} />
        </section>

        <footer className="composer">
          <form
            onSubmit={event => {
              event.preventDefault();
              askQuestion(question);
            }}
          >
            <input
              value={question}
              onChange={event =>
                setQuestion(event.target.value)
              }
              placeholder="Ask anything about your company documents..."
            />

            <button
              type="submit"
              disabled={loading || !question.trim()}
              aria-label="Send question"
            >
              <Send size={20} />
            </button>
          </form>

          <p>
            AI-generated answers. Verify important
            information using the cited documents.
          </p>
        </footer>
      </main>
    </div>
  );
}

export default App;
