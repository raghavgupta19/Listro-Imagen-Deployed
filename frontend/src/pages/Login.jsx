import React, { useState } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';

/**
 * Login Component
 * - Receives credentials from Listro (from URL params or form)
 * - Sends credentials to backend for verification
 * - Redirects to dashboard with JWT token on success
 */
function Login() {
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  /**
   * Handle login submission
   * Sends credentials to backend for verification
   * Redirects to dashboard on success
   */
  const handleLogin = async (e) => {
    e.preventDefault();
    setError(null);
    setLoading(true);

    try {
      if (!email || !password) {
        setError('Please enter both email and password');
        setLoading(false);
        return;
      }

      const backendURL = 'https://listro-imagen-nodebackend-648176215467.asia-south1.run.app';

      // Step 1: Verify login credentials
      const loginResponse = await axios.post(
        `${backendURL}/auth/login`,
        {
          email: email.trim(),
          password: password
        },
        {
          headers: {
            'Content-Type': 'application/json'
          }
        }
      );

      if (!loginResponse.data.success) {
        setError(loginResponse.data.error || 'Invalid Imagen credentials');
        setLoading(false);
        return;
      }

      // Step 2: Get ID token for authenticated API calls
      const tokenResponse = await axios.post(
        `${backendURL}/auth/token`,
        {
          email: email.trim(),
          password: password
        },
        {
          headers: {
            'Content-Type': 'application/json'
          }
        }
      );

      if (tokenResponse.data.success && tokenResponse.data.token) {
        // Store token in localStorage
        localStorage.setItem('idToken', tokenResponse.data.token);
        localStorage.setItem('userEmail', email.trim());

        // Redirect to dashboard
        window.location.href = `https://listro-imagen-frontend-mzhpbbuvma-el.a.run.app/dashboard?email=${tokenResponse.data.email}`;
      } else {
        setError('Failed to generate authentication token');
      }
    } catch (err) {
      console.error('Login error:', err);
      if (err.response?.data?.error) {
        setError(err.response.data.error);
      } else if (err.message === 'Network Error') {
        setError('Cannot connect to authentication server.');
      } else {
        setError('Invalid Imagen credentials');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.container}>
      <div style={styles.loginBox}>
        <h1 style={styles.title}>LISTRO</h1>
        <h2 style={styles.subtitle}>IMAGEN</h2>
        <p style={styles.tagline}>Listro-Powered Image Creation</p>

        <form onSubmit={handleLogin} style={styles.form}>
          <div style={styles.formGroup}>
            <label style={styles.label}>Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="your@email.com"
              disabled={loading}
              style={styles.input}
            />
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter your password"
              disabled={loading}
              style={styles.input}
            />
          </div>

          {error && (
            <div style={styles.error}>
              <span>⚠️</span> {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            style={{
              ...styles.button,
              opacity: loading ? 0.6 : 1,
              cursor: loading ? 'not-allowed' : 'pointer'
            }}
          >
            {loading ? '🔄 Logging in...' : 'Sign in to Imagen Resource'}
          </button>
        </form>

        <div style={styles.info}>
          <p>Login using credentials from Google Sheets</p>
        </div>
      </div>
    </div>
  );
}

const styles = {
  container: {
    minHeight: '100vh',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    display: 'flex',
    justifyContent: 'center',
    alignItems: 'center',
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
  },
  loginBox: {
    background: 'rgba(20, 10, 40, 0.8)',
    backdropFilter: 'blur(10px)',
    borderRadius: '20px',
    border: '1px solid rgba(255, 0, 255, 0.2)',
    padding: '50px',
    width: '100%',
    maxWidth: '400px',
    boxShadow: '0 20px 60px rgba(0, 0, 0, 0.3)',
  },
  title: {
    fontSize: '48px',
    fontWeight: 'bold',
    color: '#fff',
    margin: '0 0 10px 0',
    textAlign: 'center',
    letterSpacing: '4px',
  },
  subtitle: {
    fontSize: '36px',
    fontWeight: 'bold',
    color: '#fff',
    margin: '0 0 20px 0',
    textAlign: 'center',
    letterSpacing: '2px',
  },
  tagline: {
    textAlign: 'center',
    color: '#aaa',
    marginBottom: '40px',
    fontSize: '14px',
  },
  form: {
    display: 'flex',
    flexDirection: 'column',
    gap: '20px',
  },
  formGroup: {
    display: 'flex',
    flexDirection: 'column',
    gap: '8px',
  },
  label: {
    color: '#ff00ff',
    fontSize: '14px',
    fontWeight: '600',
    textTransform: 'uppercase',
  },
  input: {
    background: 'rgba(255, 0, 255, 0.05)',
    border: '2px solid rgba(255, 0, 255, 0.3)',
    borderRadius: '8px',
    padding: '12px',
    color: '#fff',
    fontSize: '14px',
    outline: 'none',
    transition: 'all 0.3s ease',
    fontFamily: 'inherit',
  },
  button: {
    background: 'linear-gradient(135deg, #ff00ff 0%, #00ffff 100%)',
    border: 'none',
    borderRadius: '50px',
    padding: '12px',
    color: '#000',
    fontSize: '16px',
    fontWeight: 'bold',
    cursor: 'pointer',
    marginTop: '20px',
    transition: 'all 0.3s ease',
  },
  error: {
    background: 'rgba(255, 0, 0, 0.2)',
    border: '1px solid rgba(255, 0, 0, 0.5)',
    color: '#ff6b6b',
    padding: '12px',
    borderRadius: '8px',
    fontSize: '14px',
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
  },
  info: {
    textAlign: 'center',
    color: '#999',
    fontSize: '12px',
    marginTop: '30px',
  },
};

export default Login;
