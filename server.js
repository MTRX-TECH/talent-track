/**
 * TALENTTRACK ENTERPRISE — MERN STACK EXPRESS API GATEWAY & SPA SERVER
 * Developed by MTRX TECH — Founder & CEO: Marapathran V
 */

require('dotenv').config();

process.on('uncaughtException', (err) => {
  console.error('[UNCAUGHT EXCEPTION]', err);
});
process.on('unhandledRejection', (reason, promise) => {
  console.error('[UNHANDLED REJECTION]', reason);
});

const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const path = require('path');
const cookieParser = require('cookie-parser');

const db = require('./server/db');
const apiRoutes = require('./server/routes/api');
const { startDbKeepAlive } = require('./server/services/dbKeepAlive');

const app = express();
const PORT = process.env.PORT || 5000;

app.disable('x-powered-by'); // Hide Express signature
app.set('trust proxy', 1); // Trust first proxy (essential for rate limiting behind PM2/NGINX)

// Security & Middleware Stack
const rateLimit = require('express-rate-limit');
const mongoSanitize = require('express-mongo-sanitize');
const xss = require('xss-clean');

// 1. Global Rate Limiting (Prevents DDoS / Scraping)
const globalLimiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 500, // Limit each IP to 500 requests per windowMs
  message: 'Too many requests from this IP, please try again after 15 minutes'
});
app.use(globalLimiter);

// 2. HTTP Header Security
app.use(helmet({
  contentSecurityPolicy: {
    directives: {
      defaultSrc: ["'self'"],
      scriptSrc: ["'self'", "'unsafe-inline'", "https://cdn.jsdelivr.net", "https://unpkg.com"],
      styleSrc: ["'self'", "'unsafe-inline'", "https://fonts.googleapis.com"],
      fontSrc: ["'self'", "https://fonts.gstatic.com", "data:"],
      imgSrc: ["'self'", "data:", "blob:"],
      connectSrc: ["'self'"]
    }
  }
}));

// 3. Prevent NoSQL Injection
app.use(mongoSanitize());

// 4. Prevent XSS (Cross-Site Scripting)
app.use(xss());

const allowedOrigins = (process.env.ALLOWED_ORIGINS || '')
  .split(',')
  .map(o => o.trim())
  .filter(Boolean);

app.use(cors({
  origin: (origin, callback) => {
    // Allow same-origin / server-to-server requests with no Origin header only if they pass gatewayGuard
    if (!origin) return callback(null, true);
    if (
      allowedOrigins.includes(origin) ||
      /^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(origin) ||
      origin.endsWith('.vercel.app') ||
      origin.endsWith('.onrender.com')
    ) {
      return callback(null, true);
    }
    return callback(new Error('CORS policy: Origin not allowed'), false);
  },
  credentials: true
}));

app.use(express.json({ 
  limit: '10mb',
  verify: (req, res, buf) => {
    if (req.originalUrl.includes('/webhook')) {
      req.rawBody = buf.toString();
    }
  }
}));
app.use(express.urlencoded({ extended: true, limit: '10mb' }));
app.use(cookieParser());

// Initialize resilient database connection (multi-candidate fallback + self-healing)
db.connectDB().catch((err) => {
  console.warn('[DATABASE BOOT WARNING] Initial connection deferred. Background recovery active:', err.message);
});
startDbKeepAlive();

// Anti-Direct-Access Gateway Guard
const gatewayGuard = (req, res, next) => {
  const openPaths = ['/healthcheck', '/public/onboard-institution/webhook'];
  if (openPaths.includes(req.path) || req.path.startsWith('/certificates/verify/')) {
    return next();
  }
  const gwHeader = req.headers['x-tt-gateway'];
  if (gwHeader !== 'talenttrack-spa-v1') {
    return res.status(403).json({
      success: false,
      message: 'Forbidden: Direct backend access is restricted. Use the authorized TalentTrack gateway.'
    });
  }
  next();
};

// API Gateway Subsystem with Auto-Reconnect & Health Check Mechanism
const dbGate = async (req, res, next) => {
  if (!db.isConnected()) {
    await db.waitForConnection(6000);
  }

  if (!db.isConnected()) {
    return res.status(503).json({
      success: false,
      message: 'Database connection is temporarily inactive. Please retry in a few moments.'
    });
  }
  next();
};

// Primary Versioned Gateway Route + Legacy /api (both protected by gatewayGuard)
app.use('/api/v1/gw', gatewayGuard, dbGate, apiRoutes);
app.use('/api', gatewayGuard, dbGate, apiRoutes);

// Serve Vanilla HTML/CSS/JS Static Frontend (public/)
const publicPath = path.join(__dirname, 'public');
app.use(express.static(publicPath));

const pageRoutes = ['about', 'login', 'superadmin', 'admin', 'hod', 'mentor', 'faculty', 'student', 'parent'];
pageRoutes.forEach((route) => {
  app.get(`/${route}`, (req, res) => {
    res.sendFile(path.join(publicPath, `${route}.html`));
  });
  app.get(`/${route}/*`, (req, res) => {
    res.sendFile(path.join(publicPath, `${route}.html`));
  });
});

// Root & Fallback
app.get('*', (req, res) => {
  if (req.path.startsWith('/api')) {
    return res.status(404).json({ success: false, message: 'API Endpoint not found.' });
  }
  res.sendFile(path.join(publicPath, 'index.html'));
});

app.listen(PORT, () => {
  console.log(`Express Gateway Listening on http://localhost:${PORT}`);
});

module.exports = app;
