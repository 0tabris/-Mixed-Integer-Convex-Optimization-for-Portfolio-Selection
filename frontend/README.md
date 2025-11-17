# Frontend - Portfolio Optimization UI

Frontend application for Mixed-Integer Convex Optimization Portfolio Selection.

## Setup

### 1. Install Dependencies

```bash
npm install
# or
yarn install
# or
pnpm install
```

### 2. Configure Environment

```bash
cp .env.example .env.local
# Edit .env.local with your API URL
```

### 3. Run Development Server

```bash
npm run dev
# or
yarn dev
# or
pnpm dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

## Project Structure

```
frontend/
├── src/
│   ├── components/    # React components
│   ├── pages/         # Page components
│   ├── services/      # API client services
│   ├── utils/         # Utility functions
│   ├── styles/        # CSS/styling
│   ├── types/         # TypeScript types
│   ├── hooks/         # Custom React hooks
│   └── context/       # React context providers
├── public/            # Static assets
└── package.json       # Dependencies
```

## Tech Stack

- **Next.js**: React framework
- **TypeScript**: Type safety
- **Tailwind CSS**: Styling
- **Axios**: HTTP client
- **Recharts**: Data visualization
- **React Hook Form**: Form management
- **Zod**: Schema validation

## Development

### Build for Production

```bash
npm run build
npm start
```

### Linting

```bash
npm run lint
```

## Environment Variables

- `NEXT_PUBLIC_API_URL`: Backend API URL (default: http://localhost:8000)
- `NEXT_PUBLIC_ENV`: Environment (development/production)



