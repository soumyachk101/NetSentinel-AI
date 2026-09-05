# NetSentinel AI — Frontend

This is the Next.js 14 frontend for NetSentinel AI, built with React, TypeScript, and Tailwind CSS.

## Features

- **Analyze Page**: Upload PCAP/CSV files for attack forecasting
- **History Page**: View past analysis sessions
- **Explainability Page**: Feature importance and model interpretation
- **About Page**: Project documentation and MITRE ATT&CK coverage

## Tech Stack

- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS with custom cybersecurity theme
- **State Management**: React Query (@tanstack/react-query)
- **Animations**: Framer Motion
- **Icons**: Lucide React
- **Charts**: Custom CSS-based visualizations

## Quick Start

### Prerequisites

- Node.js 18+
- npm or yarn
- Backend API running at `http://localhost:8000`

### Development

```bash
# Install dependencies
cd frontend
npm install

# Start development server
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

### Production Build

```bash
cd frontend
npm run build
npm start
```

### Docker

```bash
# Build and run with docker-compose
docker compose up frontend --build

# Or build standalone
docker build -f Dockerfile.frontend -t netsentinel-frontend .
docker run -p 3000:3000 netsentinel-frontend
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `NEXT_PUBLIC_API_URL` | Backend API URL | `http://localhost:8000` |

## Project Structure

```
frontend/
├── src/
│ ├── app/ # Next.js App Router pages
│ │ ├── analyze/ # Analysis page
│ │ ├── history/ # History page
│ │ ├── explain/ # Explainability page
│ │ ├── about/ # About page
│ │ ├── layout.tsx # Root layout
│ │ └── page.tsx # Home redirect
│ ├── components/
│ │ ├── ui/ # Reusable UI components
│ │ ├── layout/ # AppShell, Sidebar, Header
│ │ └── providers/ # React Query provider
│ ├── services/ # API service functions
│ ├── hooks/ # Custom React hooks
│ ├── lib/ # Utilities, API client
│ └── types/ # TypeScript interfaces
├── public/ # Static assets
└── package.json
```

## API Integration

The frontend connects to the NetSentinel AI FastAPI backend. Key endpoints:

- `POST /api/v1/analyze` — Upload and analyze traffic file
- `GET /api/v1/status/{session_id}` — Check analysis status
- `GET /api/v1/results/{session_id}` — Get analysis results
- `GET /api/v1/health` — Health check

## Development Notes

- All API calls use React Query for caching and state management
- Dark cybersecurity theme with cyan accents
- Fully responsive (mobile sidebar becomes bottom nav)
- Accessible: keyboard navigation, ARIA labels

## License

MIT
