# ContractCheck AI Frontend

Modern Next.js frontend for the ContractCheck AI platform with Apple/Tesla-inspired design.

## Tech Stack

- **Framework:** Next.js 14 (App Router)
- **Styling:** TailwindCSS + tailwindcss-animate
- **UI Components:** shadcn/ui (custom implementation)
- **Animations:** Framer Motion
- **State:** Zustand
- **Authentication:** Supabase Auth
- **Payments:** Stripe

## Getting Started

### Prerequisites

- Node.js 20+
- npm or yarn

### Installation

```bash
# Install dependencies
npm install

# Copy environment variables
cp .env.example .env.local

# Edit .env.local with your credentials
```

### Development

```bash
# Start development server
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

### Build

```bash
# Build for production
npm run build

# Start production server
npm run start
```

## Project Structure

```
src/
├── app/                    # Next.js App Router pages
│   ├── (auth)/            # Authentication pages
│   │   ├── login/
│   │   └── signup/
│   ├── (dashboard)/       # Protected dashboard pages
│   │   ├── dashboard/
│   │   ├── upload/
│   │   ├── processing/
│   │   ├── report/
│   │   └── share/
│   ├── pricing/           # Pricing page
│   ├── layout.tsx         # Root layout
│   └── page.tsx           # Landing page
│
├── components/            # React components
│   ├── ui/               # Base UI components (shadcn/ui)
│   ├── upload/           # Upload components
│   ├── report/           # Report display components
│   └── shared/           # Shared components (Header, Footer, etc.)
│
├── lib/                   # Utilities and API client
│   ├── api.ts            # API client
│   ├── supabase.ts       # Supabase client
│   ├── stripe.ts         # Stripe client
│   └── utils.ts          # Utility functions
│
├── hooks/                 # Custom React hooks
├── types/                 # TypeScript types
└── styles/                # Global styles
    └── globals.css       # Global CSS + Tailwind
```

## Pages

### Public Pages

- **/** - Landing page with hero, features, and CTA
- **/pricing** - Pricing plans and FAQ
- **/login** - User login
- **/signup** - User registration

### Protected Pages

- **/dashboard** - User dashboard with contract history
- **/upload** - Contract upload with drag & drop
- **/processing** - Animated processing status
- **/report** - Full analysis report view
- **/report/shared/[token]** - Shared report view

## Components

### UI Components (shadcn/ui style)

- `Button` - Primary, secondary, outline, ghost, premium variants
- `Card` - Card container with header, content, footer
- `Input` - Form input with focus states
- `Label` - Form label
- `Progress` - Animated progress bar

### Feature Components

- `UploadComponent` - Drag & drop PDF upload with progress
- `RiskScoreComponent` - Animated circular risk score display
- `ReportCard` - Risk item card with severity styling
- `PropertySummary` - Property details summary
- `PricingTable` - Pricing plan comparison
- `ShareButton` - Shareable link with copy functionality

### Layout Components

- `Header` - Navigation header with glass morphism
- `Footer` - Footer with links and social icons

## Design System

### Colors

```css
--primary: Blue 500-600
--success: Emerald 500
--warning: Amber 500
--danger: Red 500
```

### Typography

- Headings: Inter, semibold, tight tracking
- Body: Inter, regular, 16px base
- Large titles: 60-80px for hero sections

### Spacing

- Generous whitespace throughout
- 8px base unit
- Large padding on cards (24-32px)

### Animations

- Smooth hover transitions (200-300ms)
- Framer Motion for page transitions
- Loading states with spinners
- Progress animations

## Environment Variables

```bash
NEXT_PUBLIC_SUPABASE_URL=your_supabase_url
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_anon_key
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=pk_test_xxx
```

## Deployment

### Vercel (Recommended)

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel --prod
```

### Other Platforms

Build the app and serve the `.next` folder:

```bash
npm run build
npm run start
```

## Testing

```bash
# Run unit tests
npm run test

# Run e2e tests
npm run test:e2e
```

## Contributing

1. Create a feature branch
2. Make your changes
3. Run tests
4. Submit a pull request

## License

MIT
