import React, { useEffect, useState } from "react"
import { createRoot } from "react-dom/client"
import "./styles.css"

const API = import.meta.env.VITE_API_URL || "http://localhost:5001/api"

async function request(path, options = {}) {
  return fetch(`${API}${path}`, options)
}

function Login({ onLogin }) {
  const [email, setEmail] = useState("admin@example.com")
  const [password, setPassword] = useState("Admin@12345")
  const [error, setError] = useState("")

  async function submit(e) {
    e.preventDefault()
    setError("")
    const res = await request("/auth/login", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({email, password})
    })
    const data = await res.json()
    if (!res.ok) {
      setError(data.error || "Login failed")
      return
    }
    localStorage.setItem("admin_jwt", data.access_token)
    onLogin(data.access_token)
  }

  return (
    <main className="center">
      <form className="card login" onSubmit={submit}>
        <h1>Product RAG</h1>
        <p>Admin login</p>
        <input value={email} onChange={e => setEmail(e.target.value)} placeholder="Email" />
        <input type="password" value={password} onChange={e => setPassword(e.target.value)} placeholder="Password" />
        {error && <div className="error">{error}</div>}
        <button>Sign in</button>
      </form>
    </main>
  )
}

function Admin({ jwt }) {
  const auth = {
    Authorization: `Bearer ${jwt}`,
    "Content-Type": "application/json"
  }

  const [providers, setProviders] = useState([])
  const [config, setConfig] = useState({
    provider: "ollama",
    model: "llama3.2:3b",
    base_url: "http://localhost:11434",
    api_key: "",
    temperature: 0.2,
    max_tokens: 1000
  })
  const [testResult, setTestResult] = useState("")
  const [domains, setDomains] = useState([])
  const [newDomain, setNewDomain] = useState("")
  const [newToken, setNewToken] = useState("")
  const [searchToken, setSearchToken] = useState("")
  const [query, setQuery] = useState("comfortable travel pants")
  const [results, setResults] = useState([])
  const [summary, setSummary] = useState(null)
  const [message, setMessage] = useState("")

  async function adminFetch(path, options = {}) {
    return request(path, {
      ...options,
      headers: {
        ...auth,
        ...(options.headers || {})
      }
    })
  }

  async function loadConfig() {
    const [p, c] = await Promise.all([
      adminFetch("/admin/llm/providers"),
      adminFetch("/admin/llm/config")
    ])
    const pd = await p.json()
    const cd = await c.json()
    setProviders(pd.providers || [])
    setConfig(prev => ({...prev, ...cd}))
  }

  async function loadDomains() {
    const res = await adminFetch("/admin/domains")
    const data = await res.json()
    setDomains(data.domains || [])
  }

  useEffect(() => {
    loadConfig()
    loadDomains()
  }, [])

  function providerChanged(value) {
    const p = providers.find(x => x.id === value)
    setConfig(prev => ({
      ...prev,
      provider: value,
      model: p?.default_model || prev.model,
      base_url: value === "ollama" ? "http://localhost:11434" : ""
    }))
  }

  async function saveLLM() {
    const res = await adminFetch("/admin/llm/config", {
      method: "PUT",
      body: JSON.stringify(config)
    })
    const data = await res.json()
    setMessage(data.error || data.message || "Saved")
  }

  async function testLLM() {
    setTestResult("Testing...")
    const res = await adminFetch("/admin/llm/test", {
      method: "POST",
      body: JSON.stringify(config)
    })
    const data = await res.json()
    setTestResult(data.ok
      ? `Connected: ${data.provider} / ${data.model}`
      : `Failed: ${data.error}`)
  }

  async function addDomain() {
    if (!newDomain) return
    await adminFetch("/admin/domains", {
      method: "POST",
      body: JSON.stringify({domain: newDomain})
    })
    setNewDomain("")
    loadDomains()
  }

  async function createToken() {
    const res = await adminFetch("/admin/tokens", {
      method: "POST",
      body: JSON.stringify({
        name: "Storefront",
        expires_in_days: 30
      })
    })
    const data = await res.json()
    setNewToken(data.token || "")
    setSearchToken(data.token || "")
  }

  async function search() {
    if (!searchToken) {
      setMessage("Create/paste an API token first.")
      return
    }

    const res = await request(
      `/search?q=${encodeURIComponent(query)}&top_k=5`,
      {
        headers: {
          "X-API-Token": searchToken,
          "Origin": window.location.origin
        }
      }
    )
    const data = await res.json()
    setResults(data.results || [])
    setMessage(data.error || "")
  }

  async function generateSummary(id) {
    const res = await request(
      `/products/${encodeURIComponent(id)}/summary`,
      {
        headers: {
          "X-API-Token": searchToken,
          "Origin": window.location.origin
        }
      }
    )
    setSummary(await res.json())
  }

  return (
    <main className="container">
      <header>
        <div>
          <h1>E-commerce RAG Admin</h1>
          <p>LLM, search access, domains and product RAG testing.</p>
        </div>
        <button onClick={() => {
          localStorage.removeItem("admin_jwt")
          location.reload()
        }}>Logout</button>
      </header>

      <section className="card">
        <h2>LLM Configuration</h2>

        <div className="form-grid">
          <label>
            Provider
            <select
              value={config.provider}
              onChange={e => providerChanged(e.target.value)}
            >
              {providers.map(p =>
                <option key={p.id} value={p.id}>
                  {p.name}
                </option>
              )}
            </select>
          </label>

          <label>
            Model
            <input
              value={config.model || ""}
              onChange={e => setConfig({...config, model: e.target.value})}
            />
          </label>

          <label>
            Base URL
            <input
              value={config.base_url || ""}
              onChange={e => setConfig({...config, base_url: e.target.value})}
              placeholder="Optional"
            />
          </label>

          <label>
            API Key
            <input
              type="password"
              value={config.api_key || ""}
              onChange={e => setConfig({...config, api_key: e.target.value})}
              placeholder={config.provider === "ollama" ? "Not required" : "Secret"}
            />
          </label>

          <label>
            Temperature
            <input
              type="number"
              step="0.1"
              min="0"
              max="2"
              value={config.temperature}
              onChange={e => setConfig({...config, temperature: Number(e.target.value)})}
            />
          </label>

          <label>
            Max tokens
            <input
              type="number"
              value={config.max_tokens}
              onChange={e => setConfig({...config, max_tokens: Number(e.target.value)})}
            />
          </label>
        </div>

        <div className="row">
          <button onClick={testLLM}>Test Connection</button>
          <button onClick={saveLLM}>Save LLM Configuration</button>
        </div>

        {testResult && <p>{testResult}</p>}
      </section>

      <section className="grid">
        <div className="card">
          <h2>API Token</h2>
          <button onClick={createToken}>Create Storefront Token</button>
          {newToken && (
            <div>
              <p><b>Copy this now. It is shown only once.</b></p>
              <textarea rows="3" value={newToken} readOnly />
            </div>
          )}
          <input
            value={searchToken}
            onChange={e => setSearchToken(e.target.value)}
            placeholder="API token for testing"
          />
        </div>

        <div className="card">
          <h2>Domain Whitelist</h2>
          <div className="row">
            <input
              value={newDomain}
              onChange={e => setNewDomain(e.target.value)}
              placeholder="shop.example.com"
            />
            <button onClick={addDomain}>Add</button>
          </div>
          <ul>
            {domains.map(d => <li key={d.id}>{d.domain}</li>)}
          </ul>
        </div>
      </section>

      <section className="card">
        <h2>Product Search</h2>
        <div className="row">
          <input
            value={query}
            onChange={e => setQuery(e.target.value)}
          />
          <button onClick={search}>Search</button>
        </div>

        {message && <p className="error">{message}</p>}

        {results.map(r => (
          <article className="result" key={r.product.product_id}>
            <div>
              <h3>{r.product.title}</h3>
              <p>{r.product.vendor} · {r.product.product_type}</p>
              <small>RRF: {Number(r.score).toFixed(5)}</small>
            </div>
            <button onClick={() => generateSummary(r.product.product_id)}>
              AI Summary
            </button>
          </article>
        ))}
      </section>

      {summary && (
        <section className="card">
          <h2>{summary.title}</h2>
          <pre>{summary.summary}</pre>
        </section>
      )}
    </main>
  )
}

function App() {
  const [jwt, setJwt] = useState(localStorage.getItem("admin_jwt"))
  return jwt ? <Admin jwt={jwt} /> : <Login onLogin={setJwt} />
}

createRoot(document.getElementById("root")).render(<App />)
