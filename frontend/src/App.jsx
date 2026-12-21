

import React, { useEffect, useState } from "react";
import "./App.css";

const API = "https://dealmind-backend-eqca.onrender.com";

function App() {
  const [page, setPage] = useState("Dashboard");
  const [deals, setDeals] = useState([]);
  const [selectedDeal, setSelectedDeal] = useState(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [result, setResult] = useState(null);
  const [search, setSearch] = useState("");
  const [transcript, setTranscript] = useState("");

  // AI CHAT STATES
  const [chatQuestion, setChatQuestion] = useState("");
  const [chatAnswer, setChatAnswer] = useState("");
  const [chatHistory, setChatHistory] = useState([]);

  const [newDeal, setNewDeal] = useState({
    customer_name: "",
    company_name: "",
    deal_value: "",
  });

  const [interaction, setInteraction] = useState({
    interaction_type: "Sales Call",
    transcript: "",
    objections: "",
    competitors: "",
    stakeholder_concerns: "",
    pricing_discussion: "",
    ai_summary: "",
  });

  async function request(path, options = {}) {
    const response = await fetch(`${API}${path}`, options);
    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
      const detail = Array.isArray(data.detail)
        ? data.detail.map((item) => item.msg).join(", ")
        : data.detail;

      throw new Error(
        typeof detail === "string"
          ? detail
          : "Request failed. Please try again."
      );
    }

    return data;
  }

  async function loadDeals() {
    try {
      setLoading(true);
      const data = await request("/deals");
      setDeals(Array.isArray(data) ? data : []);
      setMessage("");
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDeals();
  }, []);

  // LOAD CHAT HISTORY WHEN AI CHAT PAGE OPENS
  useEffect(() => {
    if (page === "AI Chat") {
      loadChatHistory();
    }
  }, [page, selectedDeal]);

  const customers = Array.from(
    new Map(
      deals.map((deal) => [
        `${deal.customer_name}-${deal.company_name}`,
        deal,
      ])
    ).values()
  ).slice(0, 5);

  const totalValue = deals.reduce(
    (sum, deal) => sum + Number(deal.deal_value || 0),
    0
  );

  const openDeals = deals.filter(
    (deal) => (deal.status || "Open").toLowerCase() === "open"
  ).length;

  const wonDeals = deals.filter(
    (deal) => (deal.status || "").toLowerCase() === "won"
  ).length;

  const lostDeals = deals.filter(
    (deal) => (deal.status || "").toLowerCase() === "lost"
  ).length;

  const averageDeal = deals.length
    ? Math.round(totalValue / deals.length)
    : 0;

  const maxDealValue = Math.max(
    ...deals.map((deal) => Number(deal.deal_value || 0)),
    1
  );

  const topDeals = [...deals]
    .sort(
      (a, b) =>
        Number(b.deal_value || 0) - Number(a.deal_value || 0)
    )
    .slice(0, 5);

  const filteredDeals = deals.filter((deal) =>
    `${deal.customer_name} ${deal.company_name}`
      .toLowerCase()
      .includes(search.toLowerCase())
  );

  async function addDeal(e) {
    e.preventDefault();

    try {
      setLoading(true);
      setMessage("");

      const params = new URLSearchParams(newDeal);

      await request(`/deals?${params.toString()}`, {
        method: "POST",
      });

      setNewDeal({
        customer_name: "",
        company_name: "",
        deal_value: "",
      });

      setMessage("Deal added successfully!");
      await loadDeals();
      setPage("Deals");
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  }

  async function runAI(type) {
    if (!selectedDeal) {
      setMessage("Please select a deal first.");
      return;
    }

    try {
      setLoading(true);
      setResult(null);
      setMessage("");

      const data = await request(
        `/deals/${selectedDeal.id}/${type}`
      );

      setResult(data);
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  }

  async function analyzeTranscript(e) {
    e.preventDefault();

    if (!selectedDeal) {
      setMessage("Please select a deal first.");
      return;
    }

    try {
      setLoading(true);
      setResult(null);
      setMessage("");

      const data = await request(
        `/deals/${selectedDeal.id}/analyze`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ transcript }),
        }
      );

      setResult(data);
      setTranscript("");
      await loadDeals();
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  }

  async function addInteraction(e) {
    e.preventDefault();

    if (!selectedDeal) {
      setMessage("Please select a deal first.");
      return;
    }

    try {
      setLoading(true);
      setMessage("");

      const params = new URLSearchParams(interaction);

      const data = await request(
        `/deals/${selectedDeal.id}/interactions?${params.toString()}`,
        { method: "POST" }
      );

      setMessage(data.message || "Interaction saved successfully!");

      setInteraction({
        interaction_type: "Sales Call",
        transcript: "",
        objections: "",
        competitors: "",
        stakeholder_concerns: "",
        pricing_discussion: "",
        ai_summary: "",
      });
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  }

  async function loadInteractions() {
    if (!selectedDeal) {
      setMessage("Select a deal first.");
      return;
    }

    await runAI("interactions");
  }

  async function loadMemory() {
    if (!selectedDeal) {
      setMessage("Select a deal first.");
      return;
    }

    await runAI("memory");
  }

  // AI CHAT FUNCTION
  async function askAIChat(e) {
    e.preventDefault();

    if (!chatQuestion.trim()) {
      setMessage("Please enter your question.");
      return;
    }

    try {
      setLoading(true);
      setMessage("");
      setChatAnswer("");

      const data = await request("/api/ai-chat/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          question: chatQuestion.trim(),
          deal_id: selectedDeal?.id || null,
        }),
      });

      setChatAnswer(data.answer || "No answer received.");
      setChatQuestion("");

      await loadChatHistory();

      setMessage("AI response generated and chat history saved!");
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  }

  // GET SAVED CHAT HISTORY
  async function loadChatHistory() {
    try {
      const params = new URLSearchParams();

      if (selectedDeal?.id) {
        params.append("deal_id", selectedDeal.id);
      }

      const query = params.toString();

      const data = await request(
        `/api/ai-chat/history${query ? `?${query}` : ""}`
      );

      setChatHistory(data.history || []);
    } catch (error) {
      setMessage(error.message);
    }
  }

  function chooseDeal(deal) {
    setSelectedDeal(deal);
    setResult(null);
    setMessage("");
  }

  const menu = [
    { name: "Dashboard", icon: "▦" },
    { name: "Customers", icon: "♙" },
    { name: "Deals", icon: "▤" },
    { name: "AI Intelligence", icon: "✧" },
    { name: "AI Chat", icon: "✦" },
    { name: "Interactions", icon: "☷" },
    { name: "Risk Analysis", icon: "⚠" },
    { name: "Strategy", icon: "♧" },
    { name: "Customer Memory", icon: "◷" },
  ];

  function formatKey(key) {
    return String(key)
      .replace(/_/g, " ")
      .replace(/([a-z])([A-Z])/g, "$1 $2")
      .replace(/\b\w/g, (letter) => letter.toUpperCase());
  }

  function formatValue(value) {
    if (value === null || value === undefined || value === "") {
      return <span className="not-available">Not available</span>;
    }

    if (typeof value === "boolean") {
      return value ? "Yes" : "No";
    }

    if (Array.isArray(value)) {
      if (value.length === 0) {
        return <span className="not-available">No data available</span>;
      }

      return (
        <ul className="result-list">
          {value.map((item, index) => (
            <li key={index}>
              {item !== null && typeof item === "object"
                ? formatObject(item)
                : String(item)}
            </li>
          ))}
        </ul>
      );
    }

    if (typeof value === "object") {
      return formatObject(value);
    }

    return String(value);
  }

  function formatObject(object) {
    return (
      <div className="nested-result">
        {Object.entries(object).map(([key, value]) => (
          <div className="result-field" key={key}>
            <strong>{formatKey(key)}</strong>
            <div>{formatValue(value)}</div>
          </div>
        ))}
      </div>
    );
  }

  function renderResult() {
    if (result === null || result === undefined) {
      return null;
    }

    const entries =
      typeof result === "object" && !Array.isArray(result)
        ? Object.entries(result)
        : [["Result", result]];

    if (entries.length === 0) {
      return (
        <div className="empty-result">
          No analysis information available.
        </div>
      );
    }

    return (
      <section className="ai-results">
        <div className="ai-results-heading">
          <div>
            <span className="result-label">AI GENERATED INSIGHTS</span>
            <h2>Analysis Results</h2>
            <p>
              Clear and organized insights from your Deal Intelligence Agent.
            </p>
          </div>
          <span className="ai-badge">✦ AI Powered</span>
        </div>

        <div className="result-grid">
          {entries.map(([key, value], index) => (
            <div className="result-card" key={key}>
              <div className="result-card-top">
                <span className={`result-number color-${index % 4}`}>
                  {index + 1}
                </span>
                <h3>{formatKey(key)}</h3>
              </div>
              <div className="result-content">
                {formatValue(value)}
              </div>
            </div>
          ))}
        </div>
      </section>
    );
  }

  function dealSelector() {
    return (
      <div className="field">
        <label>Select Deal</label>
        <select
          value={selectedDeal?.id || ""}
          onChange={(e) => {
            const deal = deals.find(
              (item) => String(item.id) === e.target.value
            );
            chooseDeal(deal || null);
          }}
        >
          <option value="">Choose a deal</option>
          {deals.map((deal) => (
            <option key={deal.id} value={deal.id}>
              {deal.customer_name} - {deal.company_name}
            </option>
          ))}
        </select>
      </div>
    );
  }

  function statusClass(status) {
    const value = (status || "Open").toLowerCase();
    if (value === "won") return "status status-won";
    if (value === "lost") return "status status-lost";
    return "status status-open";
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-icon">✦</span>
          <span>DealMind</span>
        </div>

        <p className="menu-title">MAIN MENU</p>

        <nav>
          {menu.map((item) => (
            <button
              key={item.name}
              className={
                page === item.name ? "nav-item active" : "nav-item"
              }
              onClick={() => {
                setPage(item.name);
                setResult(null);
                setMessage("");
              }}
            >
              <span>{item.icon}</span>
              {item.name}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <span className="online-dot"></span>
          AI Sales Assistant
          <small>System Online</small>
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div>
            <h2>{page}</h2>
            <p>Deal Intelligence Agent / {page}</p>
          </div>
          <button className="refresh-btn" onClick={loadDeals}>
            ↻ Refresh
          </button>
        </header>

        {message && (
          <div className="notice">
            {message}
            <button onClick={() => setMessage("")}>×</button>
          </div>
        )}

        {loading && <p className="loading">Loading...</p>}

        {/* DASHBOARD */}
        {!loading && page === "Dashboard" && (
          <>
            <div className="welcome">
              <div>
                <span className="welcome-label">DEALMIND OVERVIEW</span>
                <h1>Welcome to DealMind</h1>
                <p>Your AI-powered sales intelligence dashboard.</p>
              </div>
              <span className="welcome-icon">✦</span>
            </div>

            <div className="stats-grid">
              <div className="stat-card">
                <div className="stat-top">
                  <span>Total Deals</span>
                  <span className="stat-icon purple">▤</span>
                </div>
                <h2>{deals.length}</h2>
                <small>All recorded deals</small>
              </div>

              <div className="stat-card">
                <div className="stat-top">
                  <span>Total Customers</span>
                  <span className="stat-icon blue">♙</span>
                </div>
                <h2>{customers.length}</h2>
                <small>Unique customers (up to 5)</small>
              </div>

              <div className="stat-card">
                <div className="stat-top">
                  <span>Total Deal Value</span>
                  <span className="stat-icon green">₹</span>
                </div>
                <h2>₹{totalValue.toLocaleString("en-IN")}</h2>
                <small>Combined deal value</small>
              </div>

              <div className="stat-card">
                <div className="stat-top">
                  <span>Open Deals</span>
                  <span className="stat-icon orange">◷</span>
                </div>
                <h2>{openDeals}</h2>
                <small>Deals currently open</small>
              </div>
            </div>

            <div className="dashboard-grid">
              <section className="panel chart-panel">
                <div className="section-heading">
                  <div>
                    <h3>Deal Status Overview</h3>
                    <p className="panel-subtitle">
                      Distribution of your sales deals
                    </p>
                  </div>
                </div>

                <div className="status-chart">
                  {[
                    { label: "Open Deals", value: openDeals, color: "bar-open" },
                    { label: "Won Deals", value: wonDeals, color: "bar-won" },
                    { label: "Lost Deals", value: lostDeals, color: "bar-lost" },
                  ].map((item) => (
                    <div className="status-chart-row" key={item.label}>
                      <div className="chart-label">
                        <span>{item.label}</span>
                        <strong>{item.value}</strong>
                      </div>
                      <div className="chart-track">
                        <div
                          className={`chart-fill ${item.color}`}
                          style={{
                            width: `${
                              deals.length
                                ? (item.value / deals.length) * 100
                                : 0
                            }%`,
                          }}
                        ></div>
                      </div>
                    </div>
                  ))}
                </div>

                <div className="chart-legend">
                  <span><i className="legend-open"></i> Open</span>
                  <span><i className="legend-won"></i> Won</span>
                  <span><i className="legend-lost"></i> Lost</span>
                </div>
              </section>

              <section className="panel chart-panel">
                <div className="section-heading">
                  <div>
                    <h3>Deal Value Analysis</h3>
                    <p className="panel-subtitle">
                      Top deals by estimated value
                    </p>
                  </div>
                </div>

                {topDeals.length > 0 ? (
                  <div className="value-chart">
                    {topDeals.map((deal) => (
                      <div className="value-chart-row" key={deal.id}>
                        <div className="value-chart-info">
                          <span>{deal.customer_name}</span>
                          <strong>
                            ₹{Number(deal.deal_value || 0).toLocaleString("en-IN")}
                          </strong>
                        </div>
                        <div className="chart-track">
                          <div
                            className="chart-fill bar-value"
                            style={{
                              width: `${
                                (Number(deal.deal_value || 0) /
                                  maxDealValue) *
                                100
                              }%`,
                            }}
                          ></div>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="empty">No deal values available.</p>
                )}
              </section>
            </div>

            <div className="stats-grid secondary-stats">
              <div className="stat-card compact-stat">
                <span>Won Deals</span>
                <h2>{wonDeals}</h2>
                <small>Successfully closed</small>
              </div>
              <div className="stat-card compact-stat">
                <span>Lost Deals</span>
                <h2>{lostDeals}</h2>
                <small>Not converted</small>
              </div>
              <div className="stat-card compact-stat">
                <span>Average Deal Value</span>
                <h2>₹{averageDeal.toLocaleString("en-IN")}</h2>
                <small>Average value per deal</small>
              </div>
            </div>

            <section className="panel">
              <div className="section-heading">
                <div>
                  <h3>Recent Deals</h3>
                  <p className="panel-subtitle">
                    Latest deals in your sales pipeline
                  </p>
                </div>
                <button onClick={() => setPage("Deals")}>View All →</button>
              </div>

              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Customer</th>
                      <th>Company</th>
                      <th>Deal Value</th>
                      <th>Status</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {deals.slice(0, 5).map((deal) => (
                      <tr key={deal.id}>
                        <td>{deal.customer_name}</td>
                        <td>{deal.company_name}</td>
                        <td>
                          ₹{Number(deal.deal_value || 0).toLocaleString("en-IN")}
                        </td>
                        <td>
                          <span className={statusClass(deal.status)}>
                            {deal.status || "Open"}
                          </span>
                        </td>
                        <td>
                          <button
                            className="small-btn"
                            onClick={() => {
                              chooseDeal(deal);
                              setPage("AI Intelligence");
                            }}
                          >
                            Analyze
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>

                {deals.length === 0 && (
                  <p className="empty">No deals available.</p>
                )}
              </div>
            </section>
          </>
        )}

        {/* CUSTOMERS */}
        {!loading && page === "Customers" && (
          <>
            <div className="page-intro">
              <h1>Customer Management</h1>
              <p>View your five customers and their deal information.</p>
            </div>

            <div className="stats-grid">
              <div className="stat-card">
                <span>Customers Displayed</span>
                <h2>{customers.length}</h2>
              </div>
            </div>

            <div className="customer-grid">
              {customers.map((customer) => (
                <div className="customer-card" key={customer.id}>
                  <div className="avatar">
                    {customer.customer_name?.charAt(0).toUpperCase()}
                  </div>
                  <h3>{customer.customer_name}</h3>
                  <p>{customer.company_name}</p>
                  <div className="customer-value">
                    ₹{Number(customer.deal_value || 0).toLocaleString("en-IN")}
                  </div>
                  <span className={statusClass(customer.status)}>
                    {customer.status || "Open"}
                  </span>
                  <button
                    className="primary-btn full"
                    onClick={() => {
                      chooseDeal(customer);
                      setPage("AI Intelligence");
                    }}
                  >
                    AI Intelligence
                  </button>
                </div>
              ))}
            </div>

            {customers.length === 0 && (
              <div className="panel empty">
                No customers found. Add deals first.
              </div>
            )}
          </>
        )}

        {/* DEALS */}
        {!loading && page === "Deals" && (
          <>
            <div className="page-intro">
              <h1>Deal Management</h1>
              <p>Create and manage sales deals.</p>
            </div>

            <section className="panel">
              <h3>Add New Deal</h3>
              <form className="deal-form" onSubmit={addDeal}>
                <div className="field">
                  <label>Customer Name</label>
                  <input
                    required
                    value={newDeal.customer_name}
                    onChange={(e) =>
                      setNewDeal({
                        ...newDeal,
                        customer_name: e.target.value,
                      })
                    }
                    placeholder="Enter customer name"
                  />
                </div>

                <div className="field">
                  <label>Company Name</label>
                  <input
                    required
                    value={newDeal.company_name}
                    onChange={(e) =>
                      setNewDeal({
                        ...newDeal,
                        company_name: e.target.value,
                      })
                    }
                    placeholder="Enter company name"
                  />
                </div>

                <div className="field">
                  <label>Deal Value</label>
                  <input
                    required
                    type="number"
                    min="0"
                    value={newDeal.deal_value}
                    onChange={(e) =>
                      setNewDeal({
                        ...newDeal,
                        deal_value: e.target.value,
                      })
                    }
                    placeholder="Enter deal value"
                  />
                </div>

                <button className="primary-btn" type="submit">
                  Add Deal
                </button>
              </form>
            </section>

            <section className="panel">
              <div className="section-heading">
                <h3>All Deals ({deals.length})</h3>
                <input
                  className="search"
                  placeholder="Search deals..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                />
              </div>

              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Customer</th>
                      <th>Company</th>
                      <th>Deal Value</th>
                      <th>Status</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredDeals.map((deal) => (
                      <tr key={deal.id}>
                        <td>#{deal.id}</td>
                        <td>{deal.customer_name}</td>
                        <td>{deal.company_name}</td>
                        <td>
                          ₹{Number(deal.deal_value || 0).toLocaleString("en-IN")}
                        </td>
                        <td>
                          <span className={statusClass(deal.status)}>
                            {deal.status || "Open"}
                          </span>
                        </td>
                        <td>
                          <button
                            className="small-btn"
                            onClick={() => {
                              chooseDeal(deal);
                              setPage("AI Intelligence");
                            }}
                          >
                            Select
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>

                {filteredDeals.length === 0 && (
                  <p className="empty">No matching deals found.</p>
                )}
              </div>
            </section>
          </>
        )}

        {/* AI INTELLIGENCE */}
        {!loading && page === "AI Intelligence" && (
          <>
            <div className="page-intro">
              <h1>AI Sales Intelligence</h1>
              <p>
                Analyze sales conversations and extract customer insights.
              </p>
            </div>

            <section className="panel">
              {dealSelector()}

              {selectedDeal && (
                <div className="selected-info">
                  Selected: {selectedDeal.customer_name} –{" "}
                  {selectedDeal.company_name}
                </div>
              )}

              <form onSubmit={analyzeTranscript}>
                <div className="field">
                  <label>Sales Call Transcript</label>
                  <textarea
                    required
                    rows="7"
                    value={transcript}
                    onChange={(e) => setTranscript(e.target.value)}
                    placeholder="Paste your sales call transcript here..."
                  />
                </div>
                <button className="primary-btn" type="submit">
                  ✦ Analyze with AI
                </button>
              </form>
            </section>

            {renderResult()}
          </>
        )}

        {/* AI CHAT */}
        {!loading && page === "AI Chat" && (
          <>
            <div className="page-intro">
              <h1>AI Sales Assistant</h1>
              <p>
                Ask questions about sales, customers and deal intelligence.
                Your conversations are saved automatically.
              </p>
            </div>

            <section className="panel">
              <h3>Ask AI Assistant</h3>

              {dealSelector()}

              {selectedDeal && (
                <div className="selected-info">
                  Selected Customer: {selectedDeal.customer_name} –{" "}
                  {selectedDeal.company_name}
                </div>
              )}

              <form onSubmit={askAIChat}>
                <div className="field">
                  <label>Your Question</label>
                  <textarea
                    rows="4"
                    required
                    value={chatQuestion}
                    onChange={(e) => setChatQuestion(e.target.value)}
                    placeholder="Example: How can I improve my sales conversion rate?"
                  />
                </div>

                <button className="primary-btn" type="submit">
                  ✦ Ask AI
                </button>
              </form>

              {chatAnswer && (
                <div className="result-card">
                  <h3>AI Answer</h3>
                  <div
                    className="result-content"
                    style={{ whiteSpace: "pre-wrap" }}
                  >
                    {chatAnswer}
                  </div>
                </div>
              )}
            </section>

            <section className="panel">
              <div className="section-heading">
                <div>
                  <h3>Chat History</h3>
                  <p className="panel-subtitle">
                    Previously asked questions and saved AI answers
                  </p>
                </div>

                <button
                  className="secondary-btn"
                  onClick={loadChatHistory}
                >
                  ↻ Refresh History
                </button>
              </div>

              {chatHistory.length > 0 ? (
                chatHistory.map((chat) => (
                  <div className="result-card" key={chat.chat_id}>
                    <div className="result-card-top">
                      <h3>{chat.customer_name || "General Chat"}</h3>
                      <span>Chat #{chat.chat_id}</span>
                    </div>

                    <div
                      className="result-content"
                      style={{ whiteSpace: "pre-wrap" }}
                    >
                      <strong>Question:</strong>
                      <p>{chat.question}</p>

                      <br />

                      <strong>AI Answer:</strong>
                      <p>{chat.answer}</p>

                      <br />

                      <small>
                        {chat.created_at
                          ? new Date(chat.created_at).toLocaleString()
                          : ""}
                      </small>
                    </div>
                  </div>
                ))
              ) : (
                <p className="empty">
                  No chat history available. Ask your first question!
                </p>
              )}
            </section>
          </>
        )}

        {/* INTERACTIONS */}
        {!loading && page === "Interactions" && (
          <>
            <div className="page-intro">
              <h1>Customer Interactions</h1>
              <p>Save sales calls and customer communication history.</p>
            </div>

            <section className="panel">
              {dealSelector()}

              <form onSubmit={addInteraction}>
                {Object.keys(interaction).map((key) => (
                  <div className="field" key={key}>
                    <label>{formatKey(key)}</label>

                    {key === "transcript" ? (
                      <textarea
                        required
                        rows="4"
                        value={interaction[key]}
                        onChange={(e) =>
                          setInteraction({
                            ...interaction,
                            [key]: e.target.value,
                          })
                        }
                        placeholder="Enter interaction transcript"
                      />
                    ) : key === "interaction_type" ? (
                      <select
                        value={interaction[key]}
                        onChange={(e) =>
                          setInteraction({
                            ...interaction,
                            [key]: e.target.value,
                          })
                        }
                      >
                        <option>Sales Call</option>
                        <option>Email</option>
                        <option>Meeting</option>
                        <option>Follow-up</option>
                      </select>
                    ) : (
                      <input
                        value={interaction[key]}
                        onChange={(e) =>
                          setInteraction({
                            ...interaction,
                            [key]: e.target.value,
                          })
                        }
                        placeholder={`Enter ${formatKey(key).toLowerCase()}`}
                      />
                    )}
                  </div>
                ))}

                <button className="primary-btn" type="submit">
                  Save Interaction
                </button>
              </form>

              <button
                className="secondary-btn"
                onClick={loadInteractions}
              >
                View Interactions
              </button>
            </section>

            {renderResult()}
          </>
        )}

        {/* RISK ANALYSIS */}
        {!loading && page === "Risk Analysis" && (
          <>
            <div className="page-intro">
              <h1>Deal Risk Analysis</h1>
              <p>Identify customer objections and deal risks using AI.</p>
            </div>

            <section className="panel">
              {dealSelector()}
              <button
                className="primary-btn"
                onClick={() => runAI("risk")}
              >
                Analyze Deal Risk
              </button>
            </section>

            {renderResult()}
          </>
        )}

        {/* STRATEGY */}
        {!loading && page === "Strategy" && (
          <>
            <div className="page-intro">
              <h1>Winning Sales Strategy</h1>
              <p>Generate recommendations for your selected deal.</p>
            </div>

            <section className="panel">
              {dealSelector()}

              <button
                className="primary-btn"
                onClick={() => runAI("strategy")}
              >
                Generate Winning Strategy
              </button>

              <div className="divider"></div>

              <button
                className="secondary-btn"
                onClick={() => runAI("briefing")}
              >
                Generate Pre-Call Briefing
              </button>
            </section>

            {renderResult()}
          </>
        )}

        {/* CUSTOMER MEMORY */}
        {!loading && page === "Customer Memory" && (
          <>
            <div className="page-intro">
              <h1>Customer Memory</h1>
              <p>Review saved customer conversations and history.</p>
            </div>

            <section className="panel">
              {dealSelector()}
              <button
                className="primary-btn"
                onClick={loadMemory}
              >
                View Customer Memory
              </button>
            </section>

            {renderResult()}
          </>
        )}

        <footer>DealMind — AI Powered Deal Intelligence Agent</footer>
      </main>
    </div>
  );
}

export default App;



