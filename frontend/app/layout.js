import '../styles/globals.css'

export const metadata = {
  title: 'ShopSphere — Scalable Marketplace',
  description: 'Multi-vendor marketplace with AI-powered personalized recommendations',
}

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
      </head>
      <body>{children}</body>
    </html>
  )
}
