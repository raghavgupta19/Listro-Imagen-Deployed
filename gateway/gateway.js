import express from 'express';
import cors from 'cors';
import httpProxy from 'http-proxy';
import dotenv from 'dotenv';

dotenv.config();

const app = express();
const PORT = process.env.PORT || 8080;

// Backend URLs from environment or defaults (internal Cloud Run DNS)
const NODE_BACKEND_URL = process.env.NODE_BACKEND_URL || 'http://listro-node-backend:7000';
const PYTHON_BACKEND_URL = process.env.PYTHON_BACKEND_URL || 'http://listro-python-backend:7001';

// Enable CORS
app.use(cors({
  origin: '*',
  methods: ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS', 'PATCH'],
  allowedHeaders: ['Content-Type', 'Authorization'],
  credentials: false
}));

app.use(express.json());

// Create proxies
const nodeProxy = httpProxy.createProxyServer({ changeOrigin: true });
const pythonProxy = httpProxy.createProxyServer({ changeOrigin: true });

// Error handling for proxies
nodeProxy.on('error', (err, req, res) => {
  console.error('Node backend proxy error:', err.message);
  res.status(503).json({ success: false, error: 'Node backend service unavailable' });
});

pythonProxy.on('error', (err, req, res) => {
  console.error('Python backend proxy error:', err.message);
  res.status(503).json({ success: false, error: 'Python backend service unavailable' });
});

/**
 * Health Check
 */
app.get('/health', (req, res) => {
  res.json({ status: 'Listro Imagen API Gateway running', timestamp: new Date().toISOString() });
});

/**
 * Auth Routes → Node Backend
 * POST /auth/login
 */
app.post('/auth/login', (req, res) => {
  console.log('📤 Routing to Node backend: /auth/login');
  nodeProxy.web(req, res, { target: NODE_BACKEND_URL });
});

/**
 * Sellers & Claims Routes → Node Backend
 * GET  /api/sellers
 * GET  /api/sellers/:sellerName/listings
 * GET  /api/claims
 * POST /api/claims
 * DELETE /api/claims/:asin
 */
app.get('/api/sellers', (req, res) => {
  console.log('📤 Routing to Node backend: GET /api/sellers');
  nodeProxy.web(req, res, { target: NODE_BACKEND_URL });
});

app.get('/api/sellers/:sellerName/listings', (req, res) => {
  console.log(`📤 Routing to Node backend: GET /api/sellers/${req.params.sellerName}/listings`);
  nodeProxy.web(req, res, { target: NODE_BACKEND_URL });
});

app.get('/api/claims', (req, res) => {
  console.log('📤 Routing to Node backend: GET /api/claims');
  nodeProxy.web(req, res, { target: NODE_BACKEND_URL });
});

app.post('/api/claims', (req, res) => {
  console.log('📤 Routing to Node backend: POST /api/claims');
  nodeProxy.web(req, res, { target: NODE_BACKEND_URL });
});

app.delete('/api/claims/:asin', (req, res) => {
  console.log(`📤 Routing to Node backend: DELETE /api/claims/${req.params.asin}`);
  nodeProxy.web(req, res, { target: NODE_BACKEND_URL });
});

/**
 * Image Generation Routes → Python Backend
 * POST /api/generate
 * POST /api/generate-image-only
 * POST /api/approve-image
 */
app.post('/api/generate', (req, res) => {
  console.log('📤 Routing to Python backend: POST /api/generate');
  pythonProxy.web(req, res, { target: PYTHON_BACKEND_URL });
});

app.post('/api/generate-image-only', (req, res) => {
  console.log('📤 Routing to Python backend: POST /api/generate-image-only');
  pythonProxy.web(req, res, { target: PYTHON_BACKEND_URL });
});

app.post('/api/approve-image', (req, res) => {
  console.log('📤 Routing to Python backend: POST /api/approve-image');
  pythonProxy.web(req, res, { target: PYTHON_BACKEND_URL });
});

/**
 * Health Checks for Backends
 */
app.get('/api/node-health', (req, res) => {
  console.log('📤 Checking Node backend health');
  nodeProxy.web(req, res, { target: NODE_BACKEND_URL + '/api/health' });
});

app.get('/api/python-health', (req, res) => {
  console.log('📤 Checking Python backend health');
  pythonProxy.web(req, res, { target: PYTHON_BACKEND_URL + '/health' });
});

/**
 * Status endpoint - Check all services
 */
app.get('/api/status', async (req, res) => {
  try {
    const nodeCheck = fetch(`${NODE_BACKEND_URL}/api/health`)
      .then(r => r.ok)
      .catch(() => false);
    
    const pythonCheck = fetch(`${PYTHON_BACKEND_URL}/health`)
      .then(r => r.ok)
      .catch(() => false);
    
    const [nodeOk, pythonOk] = await Promise.all([nodeCheck, pythonCheck]);
    
    res.json({
      gateway: 'healthy',
      node_backend: nodeOk ? 'healthy' : 'unhealthy',
      python_backend: pythonOk ? 'healthy' : 'unhealthy',
      timestamp: new Date().toISOString()
    });
  } catch (error) {
    res.status(500).json({
      gateway: 'healthy',
      error: error.message
    });
  }
});

/**
 * 404 handler
 */
app.use((req, res) => {
  res.status(404).json({
    success: false,
    error: 'Endpoint not found',
    path: req.path,
    method: req.method
  });
});

/**
 * Start server
 */
app.listen(PORT, () => {
  console.log(`
╔══════════════════════════════════════════════════════╗
║  🌐 Listro Imagen API Gateway                        ║
║                                                      ║
║  Gateway running on:  http://0.0.0.0:${PORT}           ║
║  Node Backend:        ${NODE_BACKEND_URL}            ║
║  Python Backend:      ${PYTHON_BACKEND_URL}          ║
╚══════════════════════════════════════════════════════╝

Available Routes:
  🔐 POST   /auth/login                  → Node backend
  📊 GET    /api/sellers                 → Node backend
  📊 GET    /api/sellers/:name/listings  → Node backend
  📋 GET    /api/claims                  → Node backend
  📋 POST   /api/claims                  → Node backend
  📋 DELETE /api/claims/:asin            → Node backend
  🖼️  POST   /api/generate                → Python backend
  🖼️  POST   /api/generate-image-only    → Python backend
  ✅ POST   /api/approve-image           → Python backend
  ❤️  GET    /health                      → Gateway health
  ❤️  GET    /api/node-health             → Node backend status
  ❤️  GET    /api/python-health           → Python backend status
  ❤️  GET    /api/status                  → All services status
  `);
});

export default app;
