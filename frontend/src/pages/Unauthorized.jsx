import React from 'react';
import { useNavigate } from 'react-router-dom';

/**
 * Unauthorized Component
 * Shown when user doesn't have proper authentication
 */
function Unauthorized() {
  const navigate = useNavigate();

  return (
    <div className="error-container">
      <h1>🔐 Unauthorized</h1>
      <p>You don't have permission to access this page.</p>
      <p>Please log in to continue.</p>

      <button
        onClick={() => window.location.href = 'http://localhost:3000/login'}
        className="error-link"
        style={{ marginRight: '10px' }}
      >
        Go to Login
      </button>

      <button
        onClick={() => navigate('/dashboard')}
        className="error-link"
      >
        Back to Dashboard
      </button>
    </div>
  );
}

export default Unauthorized;
