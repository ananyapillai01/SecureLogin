
import { useEffect, useState } from 'react'
import './App.css'

const API_BASE = '/api/auth'

function App() {
  const [view, setView] = useState('login')
  const [user, setUser] = useState(null)
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')
  const [messageType, setMessageType] = useState('error')

useEffect(() => {
  async function checkSession() {
    try {
      const response = await fetch(`${API_BASE}/me`, {
        credentials: 'include',
      })

      if (response.ok) {
        const userData = await response.json()
        setUser(userData)
        setView('dashboard')
      }
    } catch {
      setMessage('Unable to connect to the server.')
    }
  }

  checkSession()
}, [])


  function showMessage(text, type = 'error') {
    setMessage(text)
    setMessageType(type)
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setLoading(true)
    setMessage('')

    const endpoint = view === 'register' ? 'register' : 'login'

    try {
      const response = await fetch(`${API_BASE}/${endpoint}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        credentials: 'include',
        body: JSON.stringify({ email, password }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Something went wrong.')
      }

      if (view === 'register') {
        setView('login')
        setPassword('')
        showMessage('Account created successfully. Please sign in.', 'success')
      } else {
        setUser(data)
        setView('dashboard')
        setPassword('')
        showMessage('Login successful!', 'success')
      }
    } catch (error) {
      showMessage(
        error.message === 'Failed to fetch'
          ? 'Unable to connect to the server. Please try again.'
          : error.message,
      )
    } finally {
      setLoading(false)
    }
  }

  async function handleLogout() {
    setLoading(true)
    setMessage('')

    try {
      const response = await fetch(`${API_BASE}/logout`, {
        method: 'POST',
        credentials: 'include',
      })

      if (!response.ok) {
        const data = await response.json()
        throw new Error(data.detail || 'Logout failed.')
      }

      setUser(null)
      setEmail('')
      setPassword('')
      setView('login')
      showMessage('You have been logged out successfully.', 'success')
    } catch (error) {
      showMessage(error.message)
    } finally {
      setLoading(false)
    }
  }

  function switchView(nextView) {
    setView(nextView)
    setPassword('')
    setMessage('')
  }

  if (view === 'dashboard' && user) {
    return (
      <main className="page">
        <header className="topbar">
          <div className="brand">
            <span className="brand-icon">S</span>
            <span>SecureLogin</span>
          </div>
          <button
            className="secondary-button"
            onClick={handleLogout}
            disabled={loading}
          >
            {loading ? 'Logging out...' : 'Logout'}
          </button>
        </header>

        <section className="dashboard-card">
          <div className="success-icon">✓</div>
          <p className="eyebrow">AUTHENTICATED SESSION</p>
          <h1>Welcome back!</h1>
          <p className="subtitle">
            You have successfully accessed your protected dashboard.
          </p>

          <div className="user-details">
            <span>Account email</span>
            <strong>{user.email}</strong>
            <span>User ID</span>
            <strong>{user.id}</strong>
            <span>Account status</span>
            <strong className="active-status">
              {user.is_active ? 'Active' : 'Inactive'}
            </strong>
          </div>

          {message && (
            <div className={`message ${messageType}`} role="status">
              {message}
            </div>
          )}
        </section>
      </main>
    )
  }

  return (
    <main className="page">
      <header className="topbar">
        <div className="brand">
          <span className="brand-icon">S</span>
          <span>SecureLogin</span>
        </div>
        <span className="topbar-label">SECURE AUTHENTICATION</span>
      </header>

      <section className="auth-layout">
        <div className="intro">
          <span className="eyebrow">YOUR ACCOUNT. YOUR SECURITY.</span>
          <h1>
            Security begins
            <br />
            with <span>trust.</span>
          </h1>
          <p>
            A secure authentication system designed to protect your
            account with modern password hashing and server-side sessions.
          </p>

          <div className="security-points">
            <div><span>✓</span> Argon2id password hashing</div>
            <div><span>✓</span> Protected server-side sessions</div>
            <div><span>✓</span> HTTP-only session cookies</div>
          </div>
        </div>

        <div className="auth-card">
          <div className="card-heading">
            <h2>{view === 'register' ? 'Create account' : 'Welcome back'}</h2>
            <p>
              {view === 'register'
                ? 'Get started by creating your account.'
                : 'Enter your details to sign in to your account.'}
            </p>
          </div>

          <div className="tabs">
            <button
              className={view === 'login' ? 'tab active' : 'tab'}
              onClick={() => switchView('login')}
              type="button"
            >
              Sign in
            </button>
            <button
              className={view === 'register' ? 'tab active' : 'tab'}
              onClick={() => switchView('register')}
              type="button"
            >
              Register
            </button>
          </div>

          <form onSubmit={handleSubmit}>
            <label htmlFor="email">Email address</label>
            <input
              id="email"
              type="email"
              placeholder="you@example.com"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              autoComplete="email"
              required
            />

            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              placeholder="Enter your password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              autoComplete={
                view === 'register' ? 'new-password' : 'current-password'
              }
              minLength={view === 'register' ? 12 : 1}
              maxLength={128}
              required
            />

            {view === 'register' && (
              <p className="field-hint">
                Use a password between 12 and 128 characters.
              </p>
            )}

            {message && (
              <div className={`message ${messageType}`} role="alert">
                {message}
              </div>
            )}

            <button
              className="primary-button"
              type="submit"
              disabled={loading}
            >
              {loading
                ? 'Please wait...'
                : view === 'register'
                  ? 'Create account'
                  : 'Sign in'}
            </button>
          </form>

          <p className="card-footer">
            {view === 'register'
              ? 'Already have an account? '
              : "Don't have an account? "}
            <button
              type="button"
              className="text-button"
              onClick={() =>
                switchView(view === 'register' ? 'login' : 'register')
              }
            >
              {view === 'register' ? 'Sign in' : 'Create one'}
            </button>
          </p>
        </div>
      </section>

      <footer className="footer">
        <span>SecureLogin</span>
        <span>Built with React + FastAPI</span>
      </footer>
    </main>
  )
}

export default App
