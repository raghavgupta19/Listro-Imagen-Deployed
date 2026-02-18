import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';

function LandingPageWelcome() {
  const [email, setEmail] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const emailParam = params.get('email');
    
    if (!emailParam) {
      console.warn('No email found in URL');
    }
    
    setEmail(emailParam);

    // Auto-redirect after 3.5 seconds to allocation page
    const redirectTimer = setTimeout(() => {
      navigate('/allocation', { state: { email: emailParam } });
    }, 3500);

    return () => clearTimeout(redirectTimer);
  }, [navigate]);

  return (
    <div style={styles.container}>
      {email ? (
        <>
          {/* Video Background */}
          <video style={styles.video} autoPlay muted>
            <source src="/videos/257749.mp4" type="video/mp4" />
            Your browser does not support the video tag.
          </video>

          {/* Overlay */}
          <div style={styles.overlay}></div>

          {/* Welcome Message */}
          <div style={styles.content}>
            <h1 style={styles.title}>
              <span style={styles.titleSpan}>Welcome to Listro Imagen</span>
            </h1>
            <p style={styles.subtitle}>Preparing your creative workspace...</p>
            <div style={styles.loader}></div>
          </div>
        </>
      ) : (
        <>
          <h1 style={styles.title}>Unauthorized Access</h1>
          <p style={styles.subtitle}>No email provided. Please log in through Listro first.</p>
        </>
      )}
    </div>
  );
}

const styles = {
  container: {
    position: 'fixed',
    top: 0,
    left: 0,
    width: '100vw',
    height: '100vh',
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: '#0a0012',
    color: '#fff',
    overflow: 'hidden',
    margin: 0,
    padding: 0
  },
  video: {
    position: 'fixed',
    top: 0,
    left: 0,
    width: '100vw',
    height: '100vh',
    objectFit: 'cover',
    zIndex: 1
  },
  overlay: {
    position: 'fixed',
    top: 0,
    left: 0,
    width: '100vw',
    height: '100vh',
    backgroundColor: 'rgba(0, 0, 0, 0.4)',
    zIndex: 2
  },
  content: {
    position: 'relative',
    zIndex: 3,
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    justifyContent: 'center',
    textAlign: 'center'
  },
  title: {
    fontSize: '0',
    marginBottom: '20px'
  },
  titleSpan: {
    fontSize: '4.5rem',
    fontWeight: '900',
    fontFamily: '"Poppins", "Arial", sans-serif',
    letterSpacing: '-2px',
    color: '#000000',
    textShadow: '0 0 50px rgba(255, 255, 255, 0.9), 0 0 30px rgba(255, 255, 255, 0.7), 0 0 10px rgba(255, 255, 255, 0.5), 0 4px 12px rgba(0, 0, 0, 0.9)',
    animation: 'fadeInBounce 1.2s cubic-bezier(0.34, 1.56, 0.64, 1)',
    filter: 'drop-shadow(0 0 30px rgba(255, 255, 255, 0.8)) drop-shadow(0 0 15px rgba(255, 255, 255, 0.6)) drop-shadow(0 2px 4px rgba(0, 0, 0, 1))',
    lineHeight: '1.1',
    WebkitTextStroke: '1px rgba(255, 255, 255, 0.8)',
    paintOrder: 'stroke fill'
  },
  subtitle: {
    fontSize: '1.4rem',
    marginBottom: '40px',
    color: '#00ffff',
    fontWeight: '300',
    letterSpacing: '3px',
    animation: 'fadeInUp 1s ease-out 0.3s both',
    textTransform: 'uppercase',
    fontFamily: '"Poppins", sans-serif'
  },
  loader: {
    width: '60px',
    height: '60px',
    border: '4px solid rgba(0, 255, 255, 0.2)',
    borderTop: '4px solid #ff00ff',
    borderRight: '4px solid #00ffff',
    borderRadius: '50%',
    animation: 'spinGlow 2s linear infinite',
    boxShadow: '0 0 20px rgba(255, 0, 255, 0.5)'
  }
};

// Add animations
const styleSheet = document.createElement('style');
styleSheet.textContent = `
  @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@700;800;900&display=swap');

  @keyframes fadeInBounce {
    0% {
      opacity: 0;
      transform: scale(0.5) translateY(50px);
    }
    60% {
      opacity: 1;
      transform: scale(1.05);
    }
    80% {
      transform: scale(0.95);
    }
    100% {
      opacity: 1;
      transform: scale(1);
    }
  }

  @keyframes fadeInUp {
    from {
      opacity: 0;
      transform: translateY(30px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }

  @keyframes spinGlow {
    0% {
      transform: rotate(0deg);
      box-shadow: 0 0 20px rgba(255, 0, 255, 0.5);
    }
    50% {
      box-shadow: 0 0 40px rgba(0, 255, 255, 0.8);
    }
    100% {
      transform: rotate(360deg);
      box-shadow: 0 0 20px rgba(255, 0, 255, 0.5);
    }
  }

  @keyframes gradientShift {
    0% {
      background-position: 0% 50%;
    }
    50% {
      background-position: 100% 50%;
    }
    100% {
      background-position: 0% 50%;
    }
  }

  * {
    margin: 0;
    padding: 0;
  }
`;
if (!document.head.querySelector('style[data-landing-animations]')) {
  styleSheet.setAttribute('data-landing-animations', 'true');
  document.head.appendChild(styleSheet);
}

export default LandingPageWelcome;
