# Soque Frontend

A Next.js frontend for the Soque social media scheduling platform. This app helps small organizations schedule social media posts based on local/cultural events, auto-generate captions in English/Nepali, and manage posting to multiple platforms.

## Features

- 📅 **Event-Based Scheduling**: Schedule posts around cultural events like Dashain, Tihar, and Holi
- 🌐 **Multi-Language Support**: Auto-generate captions in English and Nepali
- 📱 **Multi-Platform Management**: Post to Facebook, Instagram, LinkedIn, and Twitter
- 📊 **Analytics Dashboard**: Track performance and engagement
- ⚙️ **Settings Management**: Configure accounts, notifications, and preferences

## Tech Stack

- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: TailwindCSS
- **UI Components**: shadcn/ui
- **Icons**: Lucide React

## Getting Started

### Prerequisites

- Node.js 18+ 
- npm or yarn

### Installation

1. Install dependencies:
```bash
npm install
```

2. Copy environment variables:
```bash
cp env.example .env.local
```

3. Update the environment variables in `.env.local` with your API endpoints and keys.

4. Run the development server:
```bash
npm run dev
```

5. Open [http://localhost:3000](http://localhost:3000) in your browser.

## Project Structure

```
frontend/
├── app/                    # Next.js App Router pages
│   ├── dashboard/         # Dashboard page
│   ├── calendar/          # Calendar page
│   ├── settings/          # Settings page
│   ├── layout.tsx         # Root layout
│   └── page.tsx           # Home page
├── components/            # Reusable UI components
│   └── ui/               # shadcn/ui components
├── hooks/                # Custom React hooks
├── lib/                  # Utilities and configurations
│   ├── api.ts           # API client
│   ├── constants.ts     # App constants
│   ├── types.ts         # TypeScript types
│   └── utils.ts         # Utility functions
├── styles/              # Global styles
│   └── globals.css      # TailwindCSS styles
└── public/              # Static assets
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run start` - Start production server
- `npm run lint` - Run ESLint

## Key Features

### Dashboard
- Overview of scheduled and published posts
- Quick stats and analytics
- Recent activity feed
- Quick action buttons

### Calendar
- View cultural events and festivals
- Schedule posts around events
- Visual calendar interface
- Event-based content planning

### Settings
- Manage connected social media accounts
- Configure notification preferences
- Set language and cultural region preferences
- Security and account management

## API Integration

The app includes a pre-configured API client (`lib/api.ts`) for communicating with the backend. Update the `NEXT_PUBLIC_API_URL` environment variable to point to your backend API.

## Customization

### Adding New Pages
1. Create a new folder in `app/` with a `page.tsx` file
2. Add navigation links in the appropriate components

### Adding New Components
1. Create components in the `components/` directory
2. Use the existing shadcn/ui components as building blocks
3. Follow the established TypeScript patterns

### Styling
- Use TailwindCSS classes for styling
- Follow the design system established by shadcn/ui
- Customize colors and themes in `tailwind.config.ts`

## Future Enhancements

- [ ] Post composer with rich text editor
- [ ] Image upload and management
- [ ] Advanced analytics and reporting
- [ ] Team collaboration features
- [ ] Content templates and automation
- [ ] Integration with more social platforms

## Contributing

1. Follow the existing code structure and patterns
2. Use TypeScript for all new code
3. Add proper error handling and loading states
4. Test components thoroughly before submitting

## License

This project is part of the Soque platform.
