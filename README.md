# Stock Analyzer & Recommendation System

A production-ready, portfolio-grade analytics platform that fuses a FastAPI quantitative backend with a Next.js + Tailwind insights dashboard. The system ingests live US and Indian (NSE/BSE) equity data, computes institutional indicators (RSI, MACD, SMA regime, ATR, volume profiles), and produces clear BUY / HOLD / SELL decisions with narrative rationale, risk heat, and position sizing guidance.

## Architecture Overview

```
.
├── app/                     # Next.js App Router views (frontend)
├── components/              # Reusable React UI components
├── lib/                     # Frontend data access + utility modules
├── backend/
│   ├── app/                 # FastAPI application modules & routers
│   ├── services/            # Indicator + recommendation engines
│   ├── tests/               # Pytest coverage for core analytics
│   └── requirements.txt     # Python dependency lock
├── public/                  # Static assets
├── package.json             # Next.js project definition
├── vercel.json              # Multi-runtime routing (Next + FastAPI)
└── README.md
```

## Backend (FastAPI)

- `GET /api/v1/stocks/{symbol}?market=US|NSE|BSE&range=6mo&interval=1d`
  - Normalizes tickers for US/NSE/BSE via Yahoo Finance
  - Computes SMA(20/50/200), RSI(14), MACD(12-26-9), ATR(14), volume profile
  - Generates deterministic BUY/HOLD/SELL recommendation, confidence score, risk notes, and position sizing advice
  - Returns clean OHLC history for charting
- `GET /health` lightweight uptime probe

Implementation highlights:
- Modular services (`market_data`, `indicators`, `recommendations`) with TTL caching to soften quote latency
- Pandas-based indicator math (no opaque third-party TA library dependency)
- Mangum adapter for Vercel Python serverless execution
- Pytest suite covering indicator calculations, recommendation scoring, and API contract (dependency overrides)

## Frontend (Next.js 14 + Tailwind + Chart.js)

- App Router client experience with instant ticker swaps
- Tailwind-driven quant aesthetic with contrast, depth, and responsive grids
- Chart.js line visualization (time-aware) of historical price closes
- Indicator tiles summarizing trend state, momentum, volatility, and participation
- Recommendation panel with rationale bullets, risk highlights, and position sizing callout

## Local Development

### 1. Install dependencies
```bash
npm install
python -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt
```

### 2. Run the FastAPI backend
```bash
uvicorn app.server:app --reload --port 8000 --app-dir backend
```

### 3. Run the Next.js dashboard
```bash
npm run dev
```

The frontend expects `NEXT_PUBLIC_API_BASE_URL` (default `/api`) – for local dual-server dev, set:
```bash
export NEXT_PUBLIC_API_BASE_URL="http://localhost:8000/api"
```

### 4. Execute tests
```bash
pytest backend/tests
```

## Deployment

The included `vercel.json` wires `/api/*` traffic to the FastAPI serverless function (`backend/main.py`) while keeping static + SSR responsibilities with Next.js. Deployment flow:

```bash
npm run build
pytest backend/tests
vercel deploy --prod --yes --token $VERCEL_TOKEN --name agentic-43009e00
```

Once deployed, validate:
```bash
curl https://agentic-43009e00.vercel.app
```

## Future Enhancements

1. Add authenticated watchlists + persisted model overrides
2. Extend indicator suite (Elliott waves, Bollinger, market breadth)
3. Integrate portfolio risk overlays (beta, correlation, VaR)
4. Stream live ticks via WebSockets for intraday dashboards

---

Crafted for portfolio showcase by a senior full-stack / quant engineer: clean layers, typed contracts, opinionated UX, and testable analytics.
