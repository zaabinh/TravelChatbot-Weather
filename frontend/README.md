# Vietnam Travel Planner - Frontend

Modern React/Next.js frontend for weather-aware travel planning to Vietnam.

## Features

- 🌍 **Location Search**: Searchable dropdown for 60+ Vietnamese destinations
- 📅 **Natural Date Input**: Supports "today", "tomorrow", "ngày mai", "tuần sau", etc.
- 🌤️ **Weather Forecasting**: Real-time weather forecasts for selected locations
- 📋 **Travel Recommendations**: AI-powered activity suggestions based on weather
- 🛡️ **Safety Insights**: Risk assessments and safety tips
- 💬 **Chat Assistant**: Conversational interface for travel planning
- 🎨 **Modern UI**: Responsive design with Tailwind CSS

## Tech Stack

- **Framework**: Next.js 16 with React 19
- **Language**: TypeScript 5.3
- **State Management**: Zustand
- **Styling**: Tailwind CSS + PostCSS
- **Forms**: React Hook Form
- **HTTP Client**: Axios
- **Date Handling**: date-fns

## Project Structure

```
frontend/
├── app/                    # Next.js app directory
│   ├── layout.tsx         # Root layout with header/footer
│   ├── page.tsx           # Home page
│   ├── trip-planner/      # Trip planning page
│   ├── chat/              # Chat assistant page
│   └── api/               # API Gateway routes
│       ├── weather/
│       │   └── predict/   # POST /api/weather/predict
│       └── health/        # GET /api/health
├── components/            # React components
│   ├── LocationSearch.tsx # Location selection
│   ├── DateInput.tsx      # Date input with natural language
│   ├── WeatherCard.tsx    # Weather display
│   └── TravelAdvicePanel.tsx # Advice/insights display
├── store/                 # Zustand state management
│   └── travelStore.ts     # Global travel state
├── lib/                   # Utility functions
│   ├── api.ts            # API client
│   └── locations.ts      # Vietnam locations data
├── types/                 # TypeScript types
│   └── index.ts          # Shared type definitions
└── styles/                # Global styles
    └── globals.css        # Tailwind + custom CSS
```

## Installation

1. Install dependencies:
```bash
npm install
```

2. Configure environment variables:
```bash
# .env.local
NEXT_PUBLIC_API_BASE=http://localhost:3000/api
NEXT_PUBLIC_BACKEND_BASE=http://localhost:8001
```

3. Start the development server:
```bash
npm run dev
```

4. Open [http://localhost:3000](http://localhost:3000) in your browser

## Development

### Running Development Server
```bash
npm run dev
```
Server runs on http://localhost:3000

### Building for Production
```bash
npm run build
npm start
```

### Type Checking
```bash
npm run type-check
```

### Linting
```bash
npm run lint
```

## API Gateway Architecture

The frontend communicates with the FastAPI backend **only through Next.js API routes** (API Gateway pattern):

```
┌─────────────────────────────────┐
│   React Frontend (Client)        │
│   (pages, components, store)     │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  Next.js API Gateway             │
│  /api/weather/predict            │
│  /api/chat                       │
│  /api/health                     │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  FastAPI Backend (port 8001)     │
│  - Date normalization            │
│  - Location resolution           │
│  - Weather prediction            │
│  - Travel insights               │
│  - Advice generation             │
└─────────────────────────────────┘
```

## Key API Endpoints

### Weather Prediction
```
POST /api/weather/predict
Request: { location: string, date_text: string }
Response: { weather, insights, advice }
```

### Chat Assistant
```
POST /api/chat
Request: { message: string, context?: { location?, date? } }
Response: { message: string, suggestions?: string[] }
```

### Health Check
```
GET /api/health
Response: { status, services }
```

## Components

### LocationSearch
Searchable dropdown for Vietnamese destinations with fuzzy matching.

```tsx
<LocationSearch
  value={location}
  onChange={setLocation}
  placeholder="Search destinations..."
/>
```

### DateInput
Natural language date input supporting Vietnamese expressions.

```tsx
<DateInput
  value={date}
  onChange={setDate}
  placeholder="Select travel date..."
/>
```

### WeatherCard
Display weather forecast data.

```tsx
<WeatherCard weather={weatherData} />
```

### TravelAdvicePanel
Display travel insights and recommendations.

```tsx
<TravelAdvicePanel insights={insights} advice={advice} />
```

## State Management (Zustand)

Global state for travel planning:

```ts
const store = useTravelStore();

// State
store.location      // Selected location
store.date         // Selected date
store.weather      // Weather forecast
store.insights     // Travel insights
store.advice       // Travel advice
store.chatHistory  // Chat messages
store.loading      // Loading state
store.error        // Error message

// Actions
store.setLocation()
store.setDate()
store.resetTrip()
store.addChatMessage()
```

## Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `NEXT_PUBLIC_API_BASE` | `http://localhost:3000/api` | Frontend API Gateway base URL |
| `NEXT_PUBLIC_BACKEND_BASE` | `http://localhost:8001` | FastAPI backend base URL |

## Testing

Test cases cover:
- Coastal destinations: Đà Nẵng
- Mountain destinations: Sa Pa  
- Urban destinations: TP.HCM, Hà Nội
- Various weather scenarios
- Natural language date inputs
- Error handling

## Deployment

### Vercel (Recommended)
```bash
vercel deploy
```

### Docker
```dockerfile
FROM node:20-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
```

### Environment Setup for Production
```env
NEXT_PUBLIC_API_BASE=https://yourdomain.com/api
NEXT_PUBLIC_BACKEND_BASE=https://api.yourdomain.com
NODE_ENV=production
```

## Troubleshooting

### Backend Connection Errors
- Verify FastAPI is running on port 8001
- Check `NEXT_PUBLIC_BACKEND_BASE` environment variable
- Ensure CORS is properly configured in FastAPI

### Date Parsing Issues
- Use ISO format: YYYY-MM-DD
- Or natural expressions: "today", "tomorrow", "ngày mai"
- See `DateInput.tsx` for supported expressions

### Location Not Found
- Check spelling and diacritics (e.g., Đà Nẵng)
- Use location ID instead of name
- See `lib/locations.ts` for all supported locations

## Contributing

1. Follow TypeScript strict mode
2. Use Tailwind CSS for styling (no inline CSS)
3. Keep components small and focused
4. Write JSDoc comments for public functions
5. Test components with various scenarios

## License

Part of CS311 Travel Chatbot Project

## Support

For issues or questions, refer to:
- Main backend: `../README.md`
- API documentation: `./ARCHITECTURE.md`
- Type definitions: `./types/index.ts`
